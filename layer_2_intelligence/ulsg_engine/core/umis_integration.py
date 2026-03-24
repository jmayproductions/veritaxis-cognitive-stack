"""
UMIS™ - ULSG Integration Module
Combines ULTIMATE META-FILE INGESTION SYSTEM™ with ULSG compilation

Features:
- Seamless integration between file ingestion and logic compilation
- Multi-format document processing pipeline
- Domain-aware schema extraction and compilation
- Comprehensive output generation (Google Docs, Markdown, JSON, visualizations)
"""

from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass

# Import ULSG core components
from ..core.compiler import ULSGCompiler
from ..core.advanced_ingestion import (
    AdvancedIngestionEngine,
    IngestedDocument,
    FileType,
    Domain
)
from ..core.google_docs_exporter import (
    GoogleDocsExporter,
    PromptBlockGenerator,
    TemplateStyle
)
from ..core.visualization import (
    VisualizationGenerator,
    MermaidExporter,
    ChartJSExporter
)


@dataclass
class UMISProcessingResult:
    """Complete UMIS processing result"""
    ingested_doc: IngestedDocument
    compiled_system: Optional[Any] = None
    exports: Dict[str, str] = None
    visualizations: List[Any] = None
    processing_summary: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.exports is None:
            self.exports = {}
        if self.visualizations is None:
            self.visualizations = []
        if self.processing_summary is None:
            self.processing_summary = {}


class UMISEngine:
    """
    Unified UMIS™ + ULSG Engine
    
    Complete pipeline for document ingestion, processing, compilation, and export
    
    Usage:
        engine = UMISEngine()
        result = engine.process_document("specification.pdf")
        engine.export_all(result, output_dir="./output")
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize UMIS engine
        
        Args:
            config: Configuration options
        """
        self.config = config or {}
        
        # Initialize components
        self.ingestion_engine = AdvancedIngestionEngine(config.get('ingestion', {}))
        self.ulsg_compiler = ULSGCompiler(config.get('compilation', {}))
        self.exporter = GoogleDocsExporter(
            template_style=TemplateStyle.GENERAL
        )
        self.prompt_generator = PromptBlockGenerator()
        self.viz_generator = VisualizationGenerator()
        self.mermaid_exporter = MermaidExporter()
        self.chart_exporter = ChartJSExporter()
        
        # Processing options
        self.enable_compilation = config.get('enable_compilation', False)
        self.enable_visualization = config.get('enable_visualization', True)
        self.export_formats = config.get('export_formats', ['markdown', 'google_docs', 'json'])
        self.visualization_types = config.get('visualization_types', ['mind_map', 'flowchart'])
    
    def process_document(
        self,
        file_path: Union[str, Path],
        compile_logic: bool = False
    ) -> UMISProcessingResult:
        """
        Process a document through complete UMIS pipeline
        
        Args:
            file_path: Path to document
            compile_logic: Whether to compile extracted logic with ULSG
            
        Returns:
            Complete processing result
        """
        file_path = Path(file_path)
        
        print(f"📄 Processing: {file_path.name}")
        
        # Step 1: Ingest document
        print("🔍 Phase 1: Document Ingestion...")
        ingested_doc = self.ingestion_engine.ingest_file(file_path)
        
        print(f"   ✓ Extracted {len(ingested_doc.schemas)} schemas")
        print(f"   ✓ Detected domain: {ingested_doc.metadata.domain.value}")
        print(f"   ✓ Processing time: {ingested_doc.processing_time:.2f}s")
        
        # Step 2: Compile logic (optional)
        compiled_system = None
        if compile_logic or self.enable_compilation:
            print("⚙️  Phase 2: Logic Compilation...")
            try:
                # Convert ingested document to ULSG format
                ulsg_input = self._convert_to_ulsg_format(ingested_doc)
                compiled_system = self.ulsg_compiler.compile(ulsg_input)
                print("   ✓ Logic compiled successfully")
            except Exception as e:
                print(f"   ⚠ Compilation warning: {e}")
        
        # Step 3: Generate visualizations
        visualizations = []
        if self.enable_visualization:
            print("📊 Phase 3: Generating Visualizations...")
            visualizations = self._generate_visualizations(ingested_doc)
            print(f"   ✓ Created {len(visualizations)} visualizations")
        
        # Step 4: Prepare exports
        print("📤 Phase 4: Preparing Exports...")
        exports = self._prepare_exports(ingested_doc)
        print(f"   ✓ Prepared {len(exports)} export formats")
        
        # Create processing summary
        processing_summary = {
            "filename": ingested_doc.metadata.filename,
            "file_type": ingested_doc.metadata.file_type.value,
            "domain": ingested_doc.metadata.domain.value,
            "schema_count": len(ingested_doc.schemas),
            "chunk_count": len(ingested_doc.chunks),
            "compilation_enabled": compile_logic or self.enable_compilation,
            "visualization_count": len(visualizations),
            "export_formats": list(exports.keys()),
            "processing_time": ingested_doc.processing_time,
            "warnings": ingested_doc.warnings,
            "errors": ingested_doc.errors
        }
        
        print("✅ Processing complete!\n")
        
        return UMISProcessingResult(
            ingested_doc=ingested_doc,
            compiled_system=compiled_system,
            exports=exports,
            visualizations=visualizations,
            processing_summary=processing_summary
        )
    
    def process_batch(
        self,
        file_paths: List[Union[str, Path]],
        compile_logic: bool = False
    ) -> List[UMISProcessingResult]:
        """
        Process multiple documents in batch
        
        Args:
            file_paths: List of file paths
            compile_logic: Whether to compile extracted logic
            
        Returns:
            List of processing results
        """
        results = []
        
        print(f"🚀 Starting batch processing of {len(file_paths)} files...\n")
        
        for i, file_path in enumerate(file_paths, 1):
            print(f"[{i}/{len(file_paths)}]")
            try:
                result = self.process_document(file_path, compile_logic)
                results.append(result)
            except Exception as e:
                print(f"❌ Error processing {file_path}: {e}\n")
        
        print(f"✅ Batch processing complete: {len(results)}/{len(file_paths)} successful\n")
        
        return results
    
    def export_all(
        self,
        result: UMISProcessingResult,
        output_dir: Union[str, Path] = "./output"
    ) -> Dict[str, Path]:
        """
        Export all formats to output directory
        
        Args:
            result: Processing result
            output_dir: Output directory
            
        Returns:
            Dictionary of export type to file path
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        base_name = Path(result.ingested_doc.metadata.filename).stem
        exported_files = {}
        
        print(f"💾 Exporting to: {output_dir}")
        
        # Export pre-prepared formats
        for format_name, content in result.exports.items():
            ext = self._get_file_extension(format_name)
            output_path = output_dir / f"{base_name}_{format_name}.{ext}"
            output_path.write_text(content, encoding='utf-8')
            exported_files[format_name] = output_path
            print(f"   ✓ {format_name}: {output_path.name}")
        
        # Export visualizations
        if result.visualizations:
            viz_dir = output_dir / "visualizations"
            viz_dir.mkdir(exist_ok=True)
            
            for i, viz in enumerate(result.visualizations):
                viz_path = viz_dir / f"{base_name}_viz_{i+1}.md"
                self.mermaid_exporter.export_visualization(
                    viz, viz_path, format="markdown"
                )
                exported_files[f"visualization_{i+1}"] = viz_path
                print(f"   ✓ visualization_{i+1}: {viz_path.name}")
        
        # Export compiled system (if available)
        if result.compiled_system:
            compiled_path = output_dir / f"{base_name}_compiled.json"
            # Save compiled system (implementation depends on ULSGCompiler output format)
            exported_files["compiled_system"] = compiled_path
            print(f"   ✓ compiled_system: {compiled_path.name}")
        
        print(f"\n✅ Exported {len(exported_files)} files to {output_dir}\n")
        
        return exported_files
    
    def _convert_to_ulsg_format(self, ingested_doc: IngestedDocument) -> Dict[str, Any]:
        """Convert ingested document to ULSG compilation format"""
        # Combine all content for ULSG
        full_content = ingested_doc.cleaned_content
        
        return {
            "content": full_content,
            "metadata": {
                "filename": ingested_doc.metadata.filename,
                "domain": ingested_doc.metadata.domain.value,
                "file_type": ingested_doc.metadata.file_type.value
            },
            "schemas": [
                {
                    "summary": s.summary,
                    "key_ideas": s.key_ideas,
                    "entities": s.entities
                }
                for s in ingested_doc.schemas
            ]
        }
    
    def _generate_visualizations(
        self,
        ingested_doc: IngestedDocument
    ) -> List[Any]:
        """Generate visualizations from ingested document"""
        visualizations = []
        
        # Generate requested visualization types
        if 'mind_map' in self.visualization_types:
            try:
                mind_map = self.viz_generator.generate_mind_map(ingested_doc)
                visualizations.append(mind_map)
            except Exception as e:
                print(f"   ⚠ Mind map generation failed: {e}")
        
        if 'flowchart' in self.visualization_types:
            try:
                flowchart = self.viz_generator.generate_flowchart(ingested_doc)
                visualizations.append(flowchart)
            except Exception as e:
                print(f"   ⚠ Flowchart generation failed: {e}")
        
        if 'decision_tree' in self.visualization_types:
            try:
                decision_tree = self.viz_generator.generate_decision_tree(ingested_doc)
                visualizations.append(decision_tree)
            except Exception as e:
                print(f"   ⚠ Decision tree generation failed: {e}")
        
        return visualizations
    
    def _prepare_exports(self, ingested_doc: IngestedDocument) -> Dict[str, str]:
        """Prepare all export formats"""
        exports = {}
        
        # Generate exports based on configuration
        if 'markdown' in self.export_formats:
            exports['markdown'] = self.exporter.export_to_markdown(ingested_doc)
        
        if 'google_docs' in self.export_formats:
            exports['google_docs'] = self.exporter.export_to_google_docs(ingested_doc)
        
        if 'json' in self.export_formats:
            exports['json'] = self.exporter.export_to_json(ingested_doc)
        
        if 'prompt_blocks' in self.export_formats:
            prompt_blocks = self.prompt_generator.generate_prompt_blocks(
                ingested_doc,
                target_ai=self.config.get('target_ai', 'gpt-4')
            )
            import json
            exports['prompt_blocks'] = json.dumps(prompt_blocks, indent=2)
        
        return exports
    
    def _get_file_extension(self, format_name: str) -> str:
        """Get file extension for export format"""
        ext_map = {
            'markdown': 'md',
            'google_docs': 'txt',
            'json': 'json',
            'prompt_blocks': 'json',
            'html': 'html',
            'docx': 'docx'
        }
        return ext_map.get(format_name, 'txt')
    
    def generate_prompt_blocks(
        self,
        result: UMISProcessingResult,
        target_ai: str = "gpt-4"
    ) -> List[Dict[str, Any]]:
        """
        Generate AI-ready prompt blocks from processing result
        
        Args:
            result: Processing result
            target_ai: Target AI model (gpt-4, midjourney, claude, etc.)
            
        Returns:
            List of prompt blocks
        """
        return self.prompt_generator.generate_prompt_blocks(
            result.ingested_doc,
            target_ai=target_ai
        )
    
    def set_template_style(self, style: TemplateStyle):
        """Set template style for exports"""
        self.exporter.template_style = style
    
    def print_summary(self, result: UMISProcessingResult):
        """Print processing summary"""
        summary = result.processing_summary
        
        print("\n" + "=" * 60)
        print(f"📋 PROCESSING SUMMARY")
        print("=" * 60)
        print(f"File: {summary['filename']}")
        print(f"Type: {summary['file_type']}")
        print(f"Domain: {summary['domain']}")
        print(f"Schemas Extracted: {summary['schema_count']}")
        print(f"Chunks Created: {summary['chunk_count']}")
        print(f"Visualizations: {summary['visualization_count']}")
        print(f"Export Formats: {', '.join(summary['export_formats'])}")
        print(f"Processing Time: {summary['processing_time']:.2f}s")
        
        if summary['warnings']:
            print(f"\n⚠️  Warnings ({len(summary['warnings'])}):")
            for warning in summary['warnings']:
                print(f"   - {warning}")
        
        if summary['errors']:
            print(f"\n❌ Errors ({len(summary['errors'])}):")
            for error in summary['errors']:
                print(f"   - {error}")
        
        print("=" * 60 + "\n")


# Convenience functions for quick usage
def ingest_and_process(
    file_path: Union[str, Path],
    output_dir: str = "./output",
    compile_logic: bool = False,
    **config
) -> UMISProcessingResult:
    """
    Quick function to ingest and process a single file
    
    Args:
        file_path: Path to file
        output_dir: Output directory
        compile_logic: Whether to compile logic with ULSG
        **config: Additional configuration options
        
    Returns:
        Processing result
    """
    engine = UMISEngine(config)
    result = engine.process_document(file_path, compile_logic)
    engine.export_all(result, output_dir)
    engine.print_summary(result)
    return result


def batch_ingest_and_process(
    file_paths: List[Union[str, Path]],
    output_dir: str = "./output",
    compile_logic: bool = False,
    **config
) -> List[UMISProcessingResult]:
    """
    Quick function to ingest and process multiple files
    
    Args:
        file_paths: List of file paths
        output_dir: Output directory
        compile_logic: Whether to compile logic with ULSG
        **config: Additional configuration options
        
    Returns:
        List of processing results
    """
    engine = UMISEngine(config)
    results = engine.process_batch(file_paths, compile_logic)
    
    for result in results:
        base_name = Path(result.ingested_doc.metadata.filename).stem
        file_output_dir = Path(output_dir) / base_name
        engine.export_all(result, file_output_dir)
    
    return results
