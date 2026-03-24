"""
PixelSynth Academy Instructor - ULTIMATE INTEGRATION
=====================================================
Complete System: 22 Base + 8 Mechanical = 30 Total Systems

THE COMPLETE TRIAD:
- Organic Domain (Quadrupeds) [OK]
- Mechanical Domain (Vehicles/Props) [OK]
- General Domain (Base 22 Systems) [OK]

This is the UNIVERSAL PIXEL ART REASONING ENGINE.
"""

import cv2
import numpy as np
from PIL import Image
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field, asdict
from pathlib import Path
import json
import os
from datetime import datetime

# Import base 22 systems
import sys
sys.path.append(str(Path(__file__).parent))

from academy_instructor_complete import (
    CompleteAcademyInstructor,
    CompleteKnowledgePack
)

# Import mechanical systems
from academy_instructor_mechanical import (
    GeometricConstructionPathExtractor,
    GeometricConstructionPath,
    VolumetricLightingExtractor,
    VolumetricLightingModel
)

from academy_instructor_mechanical_part2 import (
    MaterialClassifier,
    MaterialClassification,
    GlobalSymmetryDetector,
    SymmetryAnalysis,
    MechanicalPerspectiveAnalyzer,
    PerspectiveAnalysis
)

from academy_instructor_mechanical_final import (
    ShadingPassReconstructionEngine,
    ShadingPassReconstruction,
    VehiclePropAnatomyExtractor,
    VehicleAnatomy,
    HardSurfaceConstructionGrammarEngine,
    HardSurfaceGrammar
)


# ============================================================
# ULTIMATE KNOWLEDGE PACK (30 SYSTEMS)
# ============================================================

@dataclass
class UltimateKnowledgePack:
    """
    Complete knowledge pack with all 30 systems
    
    BASE 22 SYSTEMS (General Domain):
    1-10: Frame semantic, temporal, brushstroke, color, layer, consistency, 
          tutorial, ML dataset, prompt, knowledge pack
    11-22: Style DNA, camera, anatomy, artifacts, shader, FX, animation,
           spatial intent, artist intent, metadata, scene mapper, grammar
    
    MECHANICAL 8 SYSTEMS (Mechanical Domain):
    23. Geometric Construction Path
    24. Volumetric Lighting Model
    25. Material Classification
    26. Global Symmetry
    27. Mechanical Perspective
    28. Shading Pass Reconstruction
    29. Vehicle/Prop Anatomy
    30. Hard-Surface Construction Grammar
    """
    
    # Metadata
    metadata: Dict[str, Any]
    
    # Base 22 systems (from CompleteKnowledgePack)
    base_knowledge_pack: CompleteKnowledgePack
    
    # Mechanical 8 systems
    geometric_construction: Optional[GeometricConstructionPath] = None
    volumetric_lighting: Optional[VolumetricLightingModel] = None
    material_classification: Optional[MaterialClassification] = None
    symmetry_analysis: Optional[SymmetryAnalysis] = None
    perspective_analysis: Optional[PerspectiveAnalysis] = None
    shading_pass_reconstruction: Optional[ShadingPassReconstruction] = None
    vehicle_anatomy: Optional[VehicleAnatomy] = None
    hard_surface_grammar: Optional[HardSurfaceGrammar] = None
    
    # Synthesis
    universal_insights: Dict[str, Any] = field(default_factory=dict)


# ============================================================
# ULTIMATE ACADEMY INSTRUCTOR (30 SYSTEMS)
# ============================================================

class UltimateAcademyInstructor:
    """
    The Universal Pixel Art Reasoning Engine
    
    30 Extraction Systems:
    - General: 22 base systems (semantic, style, grammar, etc.)
    - Mechanical: 8 hard-surface systems (construction, lighting, materials, etc.)
    
    Capabilities:
    - Organic sprite analysis (creatures, characters)
    - Mechanical object analysis (vehicles, props, buildings)
    - Tutorial reconstruction (step-by-step)
    - Style DNA extraction ("make it like X")
    - Grammar-based validation and correction
    - Intent reconstruction (why decisions were made)
    - Scene-to-sprite mapping (production pipeline)
    - ML dataset generation (YOLO, ControlNet, LoRA)
    
    This is a GENERATIONAL PRODUCT.
    """
    
    def __init__(self):
        print("="*80)
        print("INITIALIZING ULTIMATE ACADEMY INSTRUCTOR")
        print("30 SYSTEMS - UNIVERSAL PIXEL ART REASONING ENGINE")
        print("="*80)
        
        # Initialize base 22 systems
        print("\n[1/3] Loading base 22 systems...")
        self.base_instructor = CompleteAcademyInstructor()
        print("  [OK] General domain: 22 systems loaded")
        
        # Initialize mechanical 8 systems
        print("\n[2/3] Loading mechanical 8 systems...")
        self.geom_constructor = GeometricConstructionPathExtractor()
        self.lighting_extractor = VolumetricLightingExtractor()
        self.material_classifier = MaterialClassifier()
        self.symmetry_detector = GlobalSymmetryDetector()
        self.perspective_analyzer = MechanicalPerspectiveAnalyzer()
        self.shading_reconstructor = ShadingPassReconstructionEngine()
        self.anatomy_extractor = VehiclePropAnatomyExtractor()
        self.grammar_engine = HardSurfaceConstructionGrammarEngine()
        print("  [OK] Mechanical domain: 8 systems loaded")
        
        print("\n[3/3] Ultimate Academy Instructor ready!")
        print("="*80)
    
    def process_ultimate(
        self,
        frames: List[np.ndarray],
        scene_context: Optional[str] = None,
        domain: str = "auto"  # "organic", "mechanical", "auto"
    ) -> UltimateKnowledgePack:
        """
        Process with all 30 systems
        
        Args:
            frames: Tutorial frames
            scene_context: Scene description for System 11
            domain: "organic", "mechanical", or "auto" (detect automatically)
        
        Returns:
            Complete knowledge pack with all extractions
        """
        
        print("\n" + "="*80)
        print("ULTIMATE ACADEMY INSTRUCTOR - PROCESSING")
        print("="*80)
        
        start_time = datetime.now()
        
        # Phase 1: Base 22 systems (always run)
        print("\n[PHASE 1/3] Running base 22 systems...")
        
        # Call base systems directly with frames (not file path)
        base_pack = self._run_base_systems(frames, scene_context)
        
        print(f"  [OK] Phase 1 complete")
        
        # Phase 2: Domain detection or mechanical systems
        print("\n[PHASE 2/3] Running mechanical domain analysis...")
        
        mechanical_results = self._run_mechanical_systems(frames, base_pack)
        
        print(f"  [OK] Phase 2 complete")
        
        # Phase 3: Synthesis
        print("\n[PHASE 3/3] Synthesizing universal insights...")
        
        insights = self._synthesize_insights(base_pack, mechanical_results)
        
        print(f"  [OK] Phase 3 complete")
        
        # Build ultimate pack
        ultimate_pack = UltimateKnowledgePack(
            metadata={
                "system_version": "Ultimate Academy Instructor v1.0",
                "total_systems": 30,
                "domains": ["general", "mechanical"],
                "frame_count": len(frames),
                "processed_at": datetime.now().isoformat(),
                "processing_time_seconds": (datetime.now() - start_time).total_seconds()
            },
            base_knowledge_pack=base_pack,
            geometric_construction=mechanical_results["geometric_construction"],
            volumetric_lighting=mechanical_results["volumetric_lighting"],
            material_classification=mechanical_results["material_classification"],
            symmetry_analysis=mechanical_results["symmetry_analysis"],
            perspective_analysis=mechanical_results["perspective_analysis"],
            shading_pass_reconstruction=mechanical_results["shading_pass_reconstruction"],
            vehicle_anatomy=mechanical_results["vehicle_anatomy"],
            hard_surface_grammar=mechanical_results["hard_surface_grammar"],
            universal_insights=insights
        )
        
        elapsed = (datetime.now() - start_time).total_seconds()
        
        print("\n" + "="*80)
        print(f"ULTIMATE PROCESSING COMPLETE - {elapsed:.2f}s")
        print("="*80)
        
        self._print_ultimate_summary(ultimate_pack)
        
        return ultimate_pack
    
    def _run_base_systems(
        self,
        frames: List[np.ndarray],
        scene_context: Optional[str]
    ) -> CompleteKnowledgePack:
        """Run base 22 systems directly on frames"""
        
        # Import step classes
        from academy_instructor_suite import TutorialStep
        
        # Create tutorial steps (simplified for direct frame processing)
        tutorial_steps = [
            TutorialStep(
                step_number=i+1,
                step_name=f"Frame {i+1}",
                description=f"Processing frame {i+1}",
                frames_involved=[i]
            )
            for i in range(min(len(frames), 10))  # Sample 10 steps
        ]
        
        # Use base instructor's internal methods
        # These work with frames directly, not paths
        print("  [1-10/22] Running foundation extraction...")
        
        # Call semantic labeler
        semantic_events = self.base_instructor.semantic_labeler.label_frames(frames)
        
        # Call temporal synthesizer
        temporal_patterns = self.base_instructor.temporal_synthesizer.synthesize_patterns(semantic_events)
        
        # Call brushstroke reconstructor
        brush_strokes = self.base_instructor.brushstroke_reconstructor.reconstruct_strokes(frames)
        
        # Call color tracker
        color_evolution = self.base_instructor.color_tracker.track_evolution(frames)
        
        # Call layer rebuilder
        structural_layers = self.base_instructor.layer_rebuilder.rebuild_layers(frames[len(frames)//2])
        
        # Call consistency checker
        consistency_issues = self.base_instructor.consistency_checker.check_consistency(frames)
        
        # Call tutorial reconstructor
        tutorial_reconstruction = tutorial_steps  # Use simplified steps
        
        # Call ML dataset builder
        ml_datasets = self.base_instructor.ml_dataset_builder.build_datasets(
            frames,
            semantic_events,
            brush_strokes,
            tutorial_steps
        )
        
        # Call prompt synthesizer
        prompt_instructions = self.base_instructor.prompt_synthesizer.synthesize_prompts(
            frames,
            semantic_events,
            tutorial_steps
        )
        
        print("  [11-22/22] Running god-tier intelligence...")
        
        # God-tier systems
        style_dna = self.base_instructor.style_extractor.extract_style_dna(frames)
        camera_projection = self.base_instructor.camera_classifier.classify_camera(frames)
        anatomy_analysis = self.base_instructor.anatomy_analyzer.analyze_anatomy(frames)
        compression_artifacts = self.base_instructor.artifact_detector.detect_artifacts(frames)
        shader_conditioning = self.base_instructor.shader_extractor.extract_shader_conditioning(frames)
        procedural_fx = self.base_instructor.fx_extractor.extract_fx_logic(frames)
        animation_archetype = self.base_instructor.animation_detector.detect_archetype(frames)
        spatial_intent = self.base_instructor.spatial_engine.analyze_intent(frames[len(frames)//2])
        artist_intent = self.base_instructor.intent_reconstructor.reconstruct_intent(
            frames,
            semantic_events,
            brush_strokes,
            tutorial_steps
        )
        contextual_metadata = self.base_instructor.metadata_builder.build_metadata(
            style_dna,
            animation_archetype,
            camera_projection,
            shader_conditioning,
            procedural_fx
        )
        
        # Scene sprite mapping
        if scene_context:
            scene_sprite_mapping = self.base_instructor.scene_mapper.map_scene_to_sprite(
                scene_context,
                style_dna,
                camera_projection
            )
        else:
            scene_sprite_mapping = {}
        
        # Pixel grammar
        pixel_grammar = self.base_instructor.grammar_engine.extract_grammar(frames)
        
        # Build complete pack
        pack = CompleteKnowledgePack(
            metadata={
                "system_version": "Complete Academy Instructor v1.0",
                "frame_count": len(frames),
                "processed_at": datetime.now().isoformat()
            },
            semantic_events=semantic_events,
            temporal_patterns=temporal_patterns,
            brush_strokes=brush_strokes,
            color_evolution=color_evolution,
            structural_layers=structural_layers,
            consistency_issues=consistency_issues,
            tutorial_reconstruction=tutorial_reconstruction,
            ml_datasets=ml_datasets,
            prompt_instructions=prompt_instructions,
            style_dna=style_dna,
            camera_projection=camera_projection,
            anatomy_analysis=anatomy_analysis,
            compression_artifacts=compression_artifacts,
            shader_conditioning=shader_conditioning,
            procedural_fx=procedural_fx,
            animation_archetype=animation_archetype,
            spatial_intent=spatial_intent,
            artist_intent=artist_intent,
            contextual_metadata=contextual_metadata,
            scene_sprite_mapping=scene_sprite_mapping,
            pixel_grammar=pixel_grammar
        )
        
        return pack
    
    def _run_mechanical_systems(
        self,
        frames: List[np.ndarray],
        base_pack: CompleteKnowledgePack
    ) -> Dict[str, Any]:
        """Run all 8 mechanical systems"""
        
        results = {}
        
        # System 23: Geometric Construction
        print("  [23/30] Geometric Construction Path Extractor...", end='\r')
        results["geometric_construction"] = self.geom_constructor.extract_construction_path(
            frames,
            base_pack.tutorial_reconstruction
        )
        print("  [23/30] Geometric Construction Path Extractor... [OK]")
        
        # System 24: Volumetric Lighting
        print("  [24/30] Volumetric Lighting Model Extractor...", end='\r')
        results["volumetric_lighting"] = self.lighting_extractor.extract_lighting_model(frames)
        print("  [24/30] Volumetric Lighting Model Extractor... [OK]")
        
        # System 25: Material Classification
        print("  [25/30] Material Classifier...", end='\r')
        results["material_classification"] = self.material_classifier.classify_materials(frames)
        print("  [25/30] Material Classifier... [OK]")
        
        # System 26: Global Symmetry
        print("  [26/30] Global Symmetry Detector...", end='\r')
        results["symmetry_analysis"] = self.symmetry_detector.detect_symmetry(frames)
        print("  [26/30] Global Symmetry Detector... [OK]")
        
        # System 27: Mechanical Perspective
        print("  [27/30] Mechanical Perspective Analyzer...", end='\r')
        results["perspective_analysis"] = self.perspective_analyzer.analyze_perspective(frames)
        print("  [27/30] Mechanical Perspective Analyzer... [OK]")
        
        # System 28: Shading Pass Reconstruction
        print("  [28/30] Shading-Pass Reconstruction Engine...", end='\r')
        results["shading_pass_reconstruction"] = self.shading_reconstructor.reconstruct_passes(
            frames,
            base_pack.tutorial_reconstruction
        )
        print("  [28/30] Shading-Pass Reconstruction Engine... [OK]")
        
        # System 29: Vehicle/Prop Anatomy
        print("  [29/30] Vehicle/Prop Anatomy Extractor...", end='\r')
        results["vehicle_anatomy"] = self.anatomy_extractor.extract_anatomy(
            frames,
            base_pack.tutorial_reconstruction
        )
        print("  [29/30] Vehicle/Prop Anatomy Extractor... [OK]")
        
        # System 30: Hard-Surface Grammar
        print("  [30/30] Hard-Surface Construction Grammar Engine...", end='\r')
        results["hard_surface_grammar"] = self.grammar_engine.extract_grammar(
            frames,
            base_pack.tutorial_reconstruction,
            results["geometric_construction"]
        )
        print("  [30/30] Hard-Surface Construction Grammar Engine... [OK]")
        
        return results
    
    def _synthesize_insights(
        self,
        base_pack: CompleteKnowledgePack,
        mechanical_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Synthesize universal insights from all 30 systems"""
        
        insights = {
            "universal_analysis": {},
            "cross_domain_patterns": [],
            "production_recommendations": [],
            "training_metadata": {}
        }
        
        # Universal analysis
        insights["universal_analysis"]["object_type"] = self._classify_object_type(
            base_pack,
            mechanical_results
        )
        
        # Cross-domain patterns
        insights["cross_domain_patterns"] = self._find_cross_domain_patterns(
            base_pack,
            mechanical_results
        )
        
        # Production recommendations
        insights["production_recommendations"] = self._generate_production_recs(
            base_pack,
            mechanical_results
        )
        
        # Training metadata
        insights["training_metadata"] = self._build_training_metadata(
            base_pack,
            mechanical_results
        )
        
        return insights
    
    def _classify_object_type(
        self,
        base_pack: CompleteKnowledgePack,
        mechanical_results: Dict
    ) -> str:
        """Classify object as organic, mechanical, or hybrid"""
        
        # Check for mechanical indicators
        has_symmetry = mechanical_results["symmetry_analysis"].is_symmetrical
        has_hard_surface = mechanical_results["hard_surface_grammar"] is not None
        
        # Check for organic indicators
        has_anatomy = base_pack.anatomy_analysis is not None
        
        if has_symmetry and has_hard_surface:
            return "mechanical"
        elif has_anatomy:
            return "organic"
        else:
            return "hybrid"
    
    def _find_cross_domain_patterns(
        self,
        base_pack: CompleteKnowledgePack,
        mechanical_results: Dict
    ) -> List[str]:
        """Find patterns that span multiple domains"""
        
        patterns = []
        
        # Check if style DNA works for mechanical
        if base_pack.style_dna and mechanical_results["geometric_construction"]:
            patterns.append("Style DNA applies to mechanical construction")
        
        # Check if shading model is consistent
        if base_pack.shader_conditioning and mechanical_results["volumetric_lighting"]:
            patterns.append("Consistent lighting model across domains")
        
        # Check grammar universality
        if base_pack.pixel_grammar and mechanical_results["hard_surface_grammar"]:
            patterns.append("Universal grammar rules detected")
        
        return patterns
    
    def _generate_production_recs(
        self,
        base_pack: CompleteKnowledgePack,
        mechanical_results: Dict
    ) -> List[str]:
        """Generate production pipeline recommendations"""
        
        recs = []
        
        # Construction order
        if mechanical_results["geometric_construction"]:
            recs.append(
                f"Build order: {' -> '.join(mechanical_results['geometric_construction'].build_order[:3])}"
            )
        
        # Material workflow
        if mechanical_results["material_classification"]:
            dominant = mechanical_results["material_classification"].dominant_material
            recs.append(f"Primary material: {dominant} - use appropriate shader")
        
        # Symmetry workflow
        if mechanical_results["symmetry_analysis"].is_symmetrical:
            recs.append("Enable symmetry mode for efficient editing")
        
        return recs
    
    def _build_training_metadata(
        self,
        base_pack: CompleteKnowledgePack,
        mechanical_results: Dict
    ) -> Dict[str, Any]:
        """Build comprehensive training metadata"""
        
        metadata = {
            "style_profile": {},
            "construction_profile": {},
            "lighting_profile": {},
            "material_profile": {}
        }
        
        # Style profile
        if base_pack.style_dna:
            metadata["style_profile"] = {
                "hue_bias": base_pack.style_dna.get("hue_bias", 0.0),
                "shading_type": base_pack.style_dna.get("shading_geometry", "unknown")
            }
        
        # Construction profile
        if mechanical_results["geometric_construction"]:
            metadata["construction_profile"] = {
                "primitive": mechanical_results["geometric_construction"].base_primitive_type,
                "build_steps": len(mechanical_results["geometric_construction"].build_order)
            }
        
        # Lighting profile
        if mechanical_results["volumetric_lighting"]:
            metadata["lighting_profile"] = {
                "direction": mechanical_results["volumetric_lighting"].light_direction,
                "contrast": mechanical_results["volumetric_lighting"].contrast_ratio
            }
        
        # Material profile
        if mechanical_results["material_classification"]:
            metadata["material_profile"] = {
                "dominant": mechanical_results["material_classification"].dominant_material,
                "count": len(mechanical_results["material_classification"].materials_detected)
            }
        
        return metadata
    
    def _print_ultimate_summary(self, pack: UltimateKnowledgePack):
        """Print ultimate extraction summary"""
        
        print("\n" + "="*80)
        print("ULTIMATE EXTRACTION SUMMARY")
        print("="*80)
        
        base = pack.base_knowledge_pack
        
        print(f"\n[BASE 22 SYSTEMS]")
        print(f"  Semantic Events: {len(base.semantic_events)}")
        print(f"  Brush Strokes: {len(base.brush_strokes)}")
        print(f"  Style DNA: {base.style_dna.get('confidence', 0):.1%} confidence")
        print(f"  Animation: {base.animation_archetype.get('archetype', 'unknown')}")
        print(f"  Grammar Rules: {len(base.pixel_grammar.get('line_break_rules', []))}")
        
        print(f"\n[MECHANICAL 8 SYSTEMS]")
        if pack.geometric_construction:
            print(f"  Construction: {pack.geometric_construction.base_primitive_type}")
        if pack.volumetric_lighting:
            print(f"  Lighting: {pack.volumetric_lighting.band_count} bands, {pack.volumetric_lighting.contrast_ratio:.2f}x contrast")
        if pack.material_classification:
            print(f"  Materials: {pack.material_classification.dominant_material} dominant")
        if pack.symmetry_analysis:
            print(f"  Symmetry: {pack.symmetry_analysis.symmetry_score:.1%} score")
        if pack.perspective_analysis:
            print(f"  Perspective: {pack.perspective_analysis.projection_type} @ {pack.perspective_analysis.viewing_angle:.1f}°")
        if pack.vehicle_anatomy:
            print(f"  Anatomy: {len(pack.vehicle_anatomy.major_components)} major components")
        
        print(f"\n[UNIVERSAL INSIGHTS]")
        for key, value in pack.universal_insights.get("universal_analysis", {}).items():
            print(f"  {key}: {value}")
        
        print("\n" + "="*80)
    
    def export_ultimate_pack(
        self,
        pack: UltimateKnowledgePack,
        output_path: str
    ):
        """
        Export ultimate knowledge pack to JSON
        
        Uses streaming writer to handle massive data
        """
        
        print(f"\n[INFO] Exporting ultimate knowledge pack to: {output_path}")
        
        # Convert to dict with custom serialization
        pack_dict = self._serialize_ultimate_pack(pack)
        
        # Write with streaming (learned from previous fix)
        total_keys = len(pack_dict)
        
        with open(output_path, 'w') as f:
            f.write('{\n')
            
            for idx, (key, value) in enumerate(pack_dict.items(), 1):
                progress_pct = (idx / total_keys) * 100
                print(f"  [{progress_pct:5.1f}%] Writing {key}...", end='\r')
                
                f.write(f'  "{key}": ')
                json.dump(value, f, separators=(',',':'), default=str)
                
                if idx < total_keys:
                    f.write(',\n')
                
                f.flush()
            
            f.write('\n}\n')
        
        print(f"\n  [OK] Ultimate pack exported: {output_path}")
    
    def _serialize_ultimate_pack(self, pack: UltimateKnowledgePack) -> Dict[str, Any]:
        """Serialize ultimate pack for JSON export"""
        
        # Start with metadata
        result = {
            "metadata": pack.metadata,
            "universal_insights": pack.universal_insights
        }
        
        # Serialize base pack (reuse existing method)
        base_serialized = self.base_instructor._serialize_knowledge_pack(pack.base_knowledge_pack)
        result["base_systems"] = base_serialized
        
        # Serialize mechanical systems
        mechanical = {}
        
        if pack.geometric_construction:
            mechanical["geometric_construction"] = asdict(pack.geometric_construction)
        
        if pack.volumetric_lighting:
            mechanical["volumetric_lighting"] = asdict(pack.volumetric_lighting)
        
        if pack.material_classification:
            # Material classification has complex nested structure
            mc = pack.material_classification
            mechanical["material_classification"] = {
                "materials_detected": mc.materials_detected,
                "material_regions": {k: [list(v) for v in vals] for k, vals in mc.material_regions.items()},
                "dominant_material": mc.dominant_material,
                "material_confidence": mc.material_confidence,
                "texture_analysis": mc.texture_analysis
            }
        
        if pack.symmetry_analysis:
            mechanical["symmetry_analysis"] = asdict(pack.symmetry_analysis)
        
        if pack.perspective_analysis:
            mechanical["perspective_analysis"] = asdict(pack.perspective_analysis)
        
        if pack.shading_pass_reconstruction:
            # Convert numpy arrays to lists
            spr = pack.shading_pass_reconstruction
            mechanical["shading_pass_reconstruction"] = {
                "pass_count": spr.pass_count,
                "pass_order": spr.pass_order,
                "region_masks": {k: v.tolist() if isinstance(v, np.ndarray) else v 
                                for k, v in spr.region_masks.items()},
                "contrast_progression": spr.contrast_progression,
                "pixel_refinements": spr.pixel_refinements,
                "reconstruction_steps": spr.reconstruction_steps
            }
        
        if pack.vehicle_anatomy:
            mechanical["vehicle_anatomy"] = asdict(pack.vehicle_anatomy)
        
        if pack.hard_surface_grammar:
            mechanical["hard_surface_grammar"] = asdict(pack.hard_surface_grammar)
        
        result["mechanical_systems"] = mechanical
        
        return result


# ============================================================
# MODULE ENTRY POINT
# ============================================================

if __name__ == "__main__":
    print("="*80)
    print("PIXELSYNTH ULTIMATE ACADEMY INSTRUCTOR")
    print("30 Systems - Universal Pixel Art Reasoning Engine")
    print("="*80)
    print("\nDOMAINS:")
    print("  [OK] General (22 systems)")
    print("  [OK] Mechanical (8 systems)")
    print("\nCAPABILITIES:")
    print("  - Tutorial reconstruction")
    print("  - Style DNA extraction")
    print("  - Construction grammar")
    print("  - Material classification")
    print("  - Lighting model extraction")
    print("  - Symmetry analysis")
    print("  - Perspective analysis")
    print("  - Vehicle/prop anatomy")
    print("  - Hard-surface grammar")
    print("  - ML dataset generation")
    print("\nThis is a GENERATIONAL PRODUCT.")
    print("="*80)
