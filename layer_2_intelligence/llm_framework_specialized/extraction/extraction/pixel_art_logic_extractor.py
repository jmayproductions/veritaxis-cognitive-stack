"""
Pixel Art Logic Mesh Extractor
Analyzes pixel art tutorials to extract creative decision-making patterns
for procedural animation generation.
"""

import cv2
import numpy as np
from PIL import Image
import torch
import json
from pathlib import Path
import logging
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
import matplotlib.pyplot as plt
from collections import defaultdict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class PixelArtRule:
    """A single creative rule extracted from pixel art"""
    rule_type: str          # "color_harmony", "shape_construction", "animation_timing", etc.
    description: str        # Human-readable description
    pattern: Dict           # The actual pattern data
    confidence: float       # How confident we are in this rule
    examples: List[str]     # Frame references where this rule appears
    layer_context: str      # Which layer this applies to (base, highlights, shadows, etc.)

@dataclass
class CreativeLogicMesh:
    """Complete logic mesh for a tutorial"""
    tutorial_name: str
    concept_focus: str              # "character_idle", "texture_building", "lighting", etc.
    extracted_rules: List[PixelArtRule]
    frame_progression: Dict         # How rules change across frames
    color_logic: Dict              # Color decision patterns
    shape_logic: Dict              # Shape construction patterns  
    animation_logic: Dict          # Movement and timing patterns
    layer_hierarchy: Dict          # How layers interact
    procedural_instructions: Dict  # Step-by-step recreation instructions
    
    def get(self, key: str, default=None):
        """Dictionary-like access for compatibility with trainer"""
        if hasattr(self, key):
            return getattr(self, key)
        # Special mappings for expected keys
        if key == 'complexity_score':
            return len(self.extracted_rules) / 10.0  # Simple complexity based on rule count
        return default

class PixelArtAnalyzer:
    """Analyzes pixel art to extract creative decision patterns"""
    
    def __init__(self):
        self.color_palettes = {}
        self.shape_patterns = {}
        self.animation_patterns = {}
        self.extracted_logics = {}
        
    def analyze_tutorial_gif(self, gif_path) -> CreativeLogicMesh:
        """Main analysis function - extracts all creative logic from a tutorial"""
        # Convert string path to Path object if needed
        if isinstance(gif_path, str):
            gif_path = Path(gif_path)
        
        logger.info(f"🎨 Analyzing creative patterns in: {gif_path.name}")
        
        # Load and decompose the GIF
        frames = self._extract_frames(gif_path)
        if not frames:
            raise ValueError(f"Could not extract frames from {gif_path}")
        
        # Identify the tutorial's main concept
        concept_focus = self._identify_concept_focus(gif_path.name, frames)
        
        # Extract different types of creative logic
        color_logic = self._analyze_color_decisions(frames)
        shape_logic = self._analyze_shape_construction(frames)
        animation_logic = self._analyze_animation_patterns(frames)
        layer_logic = self._analyze_layer_hierarchy(frames)
        
        # Extract specific rules and patterns
        extracted_rules = self._extract_creative_rules(
            frames, color_logic, shape_logic, animation_logic, layer_logic
        )
        
        # Build frame progression analysis
        frame_progression = self._analyze_frame_progression(frames, extracted_rules)
        
        # Generate procedural instructions
        procedural_instructions = self._generate_procedural_steps(
            extracted_rules, frame_progression
        )
        
        return CreativeLogicMesh(
            tutorial_name=gif_path.stem,
            concept_focus=concept_focus,
            extracted_rules=extracted_rules,
            frame_progression=frame_progression,
            color_logic=color_logic,
            shape_logic=shape_logic,
            animation_logic=animation_logic,
            layer_hierarchy=layer_logic,
            procedural_instructions=procedural_instructions
        )
    
    def _extract_frames(self, gif_path: Path) -> List[np.ndarray]:
        """Extract all frames from GIF"""
        frames = []
        try:
            with Image.open(gif_path) as gif:
                for frame_idx in range(gif.n_frames):
                    gif.seek(frame_idx)
                    frame = np.array(gif.convert('RGB'))
                    frames.append(frame)
                    
                    if frame_idx > 100:  # Limit to prevent memory issues
                        break
                        
        except Exception as e:
            logger.error(f"Error extracting frames: {e}")
            return []
            
        logger.info(f"📺 Extracted {len(frames)} frames from tutorial")
        return frames
    
    def _identify_concept_focus(self, filename: str, frames: List[np.ndarray]) -> str:
        """Identify what creative concept this tutorial teaches"""
        filename_lower = filename.lower()
        
        # Concept mapping based on filename patterns
        concept_map = {
            'idle': 'character_animation_idle',
            'walk': 'character_animation_walk', 
            'texture': 'texture_construction',
            'lighting': 'lighting_technique',
            'shading': 'shading_technique',
            'castle': 'environment_architecture',
            'dungeon': 'environment_tileset',
            'vampire': 'character_design',
            'monster': 'creature_design',
            'seaside': 'environment_natural',
            'grass': 'texture_organic',
            'brick': 'texture_architectural',
            'fire': 'effect_animation',
            'water': 'effect_liquid',
            'pixel': 'pixel_art_fundamentals'
        }
        
        for keyword, concept in concept_map.items():
            if keyword in filename_lower:
                logger.info(f"🎯 Identified concept focus: {concept}")
                return concept
                
        # Fallback: analyze first frame for concept clues
        return self._analyze_frame_for_concept(frames[0]) if frames else 'unknown_concept'
    
    def _analyze_frame_for_concept(self, frame: np.ndarray) -> str:
        """Analyze frame content to guess the concept"""
        h, w, c = frame.shape
        
        # Simple heuristics based on frame properties
        unique_colors = len(np.unique(frame.reshape(-1, 3), axis=0))
        
        if unique_colors < 10:
            return 'pixel_art_simple'
        elif unique_colors < 50:
            return 'pixel_art_intermediate' 
        else:
            return 'pixel_art_complex'
    
    def _analyze_color_decisions(self, frames: List[np.ndarray]) -> Dict:
        """Extract color usage patterns and decision logic"""
        color_logic = {
            'palette_evolution': [],
            'color_relationships': {},
            'harmony_rules': [],
            'contrast_patterns': {},
            'color_temperature_shifts': []
        }
        
        for frame_idx, frame in enumerate(frames):
            # Extract unique colors (palette)
            unique_colors = self._extract_palette(frame)
            color_logic['palette_evolution'].append({
                'frame': frame_idx,
                'colors': unique_colors.tolist(),
                'color_count': len(unique_colors)
            })
            
            # Analyze color relationships
            if len(unique_colors) > 1:
                relationships = self._analyze_color_relationships(unique_colors)
                color_logic['color_relationships'][frame_idx] = relationships
        
        # Find harmony patterns across frames
        color_logic['harmony_rules'] = self._extract_color_harmony_rules(
            color_logic['palette_evolution']
        )
        
        logger.info(f"🎨 Color analysis: Found {len(color_logic['harmony_rules'])} harmony patterns")
        return color_logic
    
    def _extract_palette(self, frame: np.ndarray) -> np.ndarray:
        """Extract unique colors from frame"""
        pixels = frame.reshape(-1, 3)
        unique_colors = np.unique(pixels, axis=0)
        
        # Filter out very similar colors (quantize slightly)
        if len(unique_colors) > 20:  # If too many colors, cluster them
            from sklearn.cluster import KMeans
            kmeans = KMeans(n_clusters=min(20, len(unique_colors)))
            kmeans.fit(unique_colors)
            unique_colors = kmeans.cluster_centers_.astype(int)
            
        return unique_colors
    
    def _analyze_color_relationships(self, colors: np.ndarray) -> Dict:
        """Analyze how colors relate to each other"""
        relationships = {
            'complementary_pairs': [],
            'analogous_groups': [],
            'triadic_sets': [],
            'dominant_color': None,
            'accent_colors': []
        }
        
        if len(colors) < 2:
            return relationships
            
        # Find dominant color (most frequent assumption)
        relationships['dominant_color'] = colors[0].tolist()
        
        # Simple complementary detection (opposite hues)
        for i, color1 in enumerate(colors):
            for j, color2 in enumerate(colors[i+1:], i+1):
                # Convert to HSV for hue analysis
                hsv1 = cv2.cvtColor(color1.reshape(1,1,3).astype(np.uint8), cv2.COLOR_RGB2HSV)[0,0]
                hsv2 = cv2.cvtColor(color2.reshape(1,1,3).astype(np.uint8), cv2.COLOR_RGB2HSV)[0,0]
                
                hue_diff = abs(int(hsv1[0]) - int(hsv2[0]))
                if 160 <= hue_diff <= 200:  # Approximately complementary
                    relationships['complementary_pairs'].append([color1.tolist(), color2.tolist()])
        
        return relationships
    
    def _extract_color_harmony_rules(self, palette_evolution: List[Dict]) -> List[PixelArtRule]:
        """Extract rules about color harmony from the tutorial"""
        rules = []
        
        # Rule: Palette size consistency  
        color_counts = [p['color_count'] for p in palette_evolution]
        avg_colors = np.mean(color_counts)
        
        if np.std(color_counts) < 2:  # Consistent palette size
            rules.append(PixelArtRule(
                rule_type="color_palette_consistency",
                description=f"Maintain palette size around {avg_colors:.0f} colors",
                pattern={'target_colors': int(avg_colors), 'tolerance': 2},
                confidence=0.8,
                examples=[f"frame_{i}" for i, p in enumerate(palette_evolution)],
                layer_context="all_layers"
            ))
        
        # Rule: Color progression patterns
        if len(palette_evolution) > 5:
            first_half = palette_evolution[:len(palette_evolution)//2]
            second_half = palette_evolution[len(palette_evolution)//2:]
            
            first_avg = np.mean([p['color_count'] for p in first_half])
            second_avg = np.mean([p['color_count'] for p in second_half])
            
            if second_avg > first_avg * 1.2:  # Colors increase over time
                rules.append(PixelArtRule(
                    rule_type="color_complexity_progression",
                    description="Gradually increase color complexity throughout animation",
                    pattern={'progression_type': 'increasing', 'rate': (second_avg - first_avg) / len(palette_evolution)},
                    confidence=0.7,
                    examples=[f"frame_{i}" for i in range(len(palette_evolution))],
                    layer_context="all_layers"
                ))
        
        return rules
    
    def _analyze_shape_construction(self, frames: List[np.ndarray]) -> Dict:
        """Analyze how shapes are constructed in the pixel art"""
        shape_logic = {
            'construction_patterns': [],
            'shape_evolution': [],
            'geometric_rules': [],
            'silhouette_analysis': []
        }
        
        for frame_idx, frame in enumerate(frames):
            # Convert to grayscale for shape analysis
            gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
            
            # Find contours (shapes)
            edges = cv2.Canny(gray, 50, 150)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Analyze each shape
            frame_shapes = []
            for contour in contours:
                if cv2.contourArea(contour) > 10:  # Filter tiny shapes
                    shape_analysis = self._analyze_single_shape(contour)
                    frame_shapes.append(shape_analysis)
            
            shape_logic['shape_evolution'].append({
                'frame': frame_idx,
                'shapes': frame_shapes,
                'shape_count': len(frame_shapes)
            })
        
        # Extract construction patterns
        shape_logic['construction_patterns'] = self._extract_construction_patterns(
            shape_logic['shape_evolution']
        )
        
        logger.info(f"🔷 Shape analysis: Found {len(shape_logic['construction_patterns'])} construction patterns")
        return shape_logic
    
    def _analyze_single_shape(self, contour) -> Dict:
        """Analyze a single shape's properties"""
        area = cv2.contourArea(contour)
        perimeter = cv2.arcLength(contour, True)
        
        # Bounding rectangle
        x, y, w, h = cv2.boundingRect(contour)
        aspect_ratio = w / h if h > 0 else 1.0
        
        # Approximation to detect shape type
        epsilon = 0.02 * cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, epsilon, True)
        vertices = len(approx)
        
        return {
            'area': int(area),
            'perimeter': int(perimeter),
            'aspect_ratio': round(aspect_ratio, 2),
            'vertices': vertices,
            'bounds': [int(x), int(y), int(w), int(h)],
            'circularity': round(4 * np.pi * area / (perimeter * perimeter), 2) if perimeter > 0 else 0
        }
    
    def _extract_construction_patterns(self, shape_evolution: List[Dict]) -> List[PixelArtRule]:
        """Extract rules about how shapes are constructed"""
        rules = []
        
        # Rule: Shape count consistency (for idle animations)
        shape_counts = [s['shape_count'] for s in shape_evolution]
        if len(shape_counts) > 3 and np.std(shape_counts) < 1:
            avg_shapes = np.mean(shape_counts)
            rules.append(PixelArtRule(
                rule_type="shape_count_consistency",
                description=f"Maintain approximately {avg_shapes:.0f} main shapes",
                pattern={'target_shapes': int(avg_shapes), 'consistency_threshold': 1},
                confidence=0.9,
                examples=[f"frame_{i}" for i in range(len(shape_evolution))],
                layer_context="silhouette_layer"
            ))
        
        # Rule: Aspect ratio preferences
        all_shapes = []
        for frame_data in shape_evolution:
            all_shapes.extend(frame_data['shapes'])
        
        if all_shapes:
            aspect_ratios = [s['aspect_ratio'] for s in all_shapes if 'aspect_ratio' in s]
            if aspect_ratios:
                common_ratio = np.median(aspect_ratios)
                rules.append(PixelArtRule(
                    rule_type="preferred_aspect_ratio",
                    description=f"Prefer shapes with aspect ratio around {common_ratio:.2f}",
                    pattern={'target_ratio': round(common_ratio, 2), 'tolerance': 0.3},
                    confidence=0.6,
                    examples=[f"shape analysis across {len(shape_evolution)} frames"],
                    layer_context="structural_elements"
                ))
        
        return rules
    
    def _analyze_animation_patterns(self, frames: List[np.ndarray]) -> Dict:
        """Analyze animation timing and movement patterns"""
        animation_logic = {
            'timing_patterns': [],
            'movement_vectors': [],
            'frame_differences': [],
            'loop_detection': {},
            'ease_patterns': []
        }
        
        if len(frames) < 2:
            return animation_logic
        
        # Analyze frame-to-frame differences
        for i in range(1, len(frames)):
            diff = cv2.absdiff(frames[i-1], frames[i])
            diff_amount = np.mean(diff)
            
            animation_logic['frame_differences'].append({
                'frame_pair': [i-1, i],
                'difference_amount': float(diff_amount),
                'significant_change': diff_amount > 10
            })
        
        # Detect animation loops
        animation_logic['loop_detection'] = self._detect_animation_loops(frames)
        
        # Extract timing patterns
        animation_logic['timing_patterns'] = self._extract_timing_patterns(
            animation_logic['frame_differences']
        )
        
        logger.info(f"🎬 Animation analysis: Found {len(animation_logic['timing_patterns'])} timing patterns")
        return animation_logic
    
    def _detect_animation_loops(self, frames: List[np.ndarray]) -> Dict:
        """Detect if the animation loops and find loop points"""
        loop_info = {
            'is_loop': False,
            'loop_start': None,
            'loop_end': None,
            'loop_length': None
        }
        
        if len(frames) < 4:
            return loop_info
        
        # Compare first and last frames
        first_frame = frames[0]
        last_frame = frames[-1]
        
        diff = cv2.absdiff(first_frame, last_frame)
        similarity = 1.0 - (np.mean(diff) / 255.0)
        
        if similarity > 0.95:  # Very similar first and last frames
            loop_info['is_loop'] = True
            loop_info['loop_start'] = 0
            loop_info['loop_end'] = len(frames) - 1
            loop_info['loop_length'] = len(frames)
        
        return loop_info
    
    def _extract_timing_patterns(self, frame_diffs: List[Dict]) -> List[PixelArtRule]:
        """Extract rules about animation timing"""
        rules = []
        
        if not frame_diffs:
            return rules
        
        # Rule: Change intensity patterns
        changes = [fd['difference_amount'] for fd in frame_diffs]
        significant_changes = [fd for fd in frame_diffs if fd['significant_change']]
        
        if len(significant_changes) > 0:
            change_frequency = len(significant_changes) / len(frame_diffs)
            
            rules.append(PixelArtRule(
                rule_type="animation_change_frequency",
                description=f"Significant visual changes occur in {change_frequency:.1%} of frame transitions",
                pattern={'change_frequency': round(change_frequency, 3), 'threshold': 10},
                confidence=0.8,
                examples=[f"frames {fd['frame_pair']}" for fd in significant_changes[:5]],
                layer_context="animation_timing"
            ))
        
        # Rule: Movement smoothness
        change_variance = np.var(changes)
        if change_variance < 50:  # Smooth animation
            rules.append(PixelArtRule(
                rule_type="smooth_animation_transitions",
                description="Maintain smooth, consistent frame-to-frame changes",
                pattern={'variance_threshold': 50, 'smoothness_factor': float(change_variance)},
                confidence=0.7,
                examples=[f"consistent changes across {len(frame_diffs)} transitions"],
                layer_context="animation_flow"
            ))
        
        return rules
    
    def _analyze_layer_hierarchy(self, frames: List[np.ndarray]) -> Dict:
        """Analyze how different visual layers are structured"""
        layer_logic = {
            'depth_layers': [],
            'color_layer_separation': {},
            'visual_hierarchy': [],
            'layer_interaction_rules': []
        }
        
        # This is simplified - in a full system you'd have more sophisticated layer detection
        for frame_idx, frame in enumerate(frames):
            # Analyze color distribution to infer layers
            unique_colors = self._extract_palette(frame)
            
            # Group colors by brightness (rough layer separation)
            brightnesses = []
            for color in unique_colors:
                brightness = np.mean(color)
                brightnesses.append(brightness)
            
            # Sort colors by brightness (dark=background, bright=foreground)
            sorted_indices = np.argsort(brightnesses)
            
            layer_info = {
                'frame': frame_idx,
                'background_colors': unique_colors[sorted_indices[:len(sorted_indices)//3]].tolist(),
                'midground_colors': unique_colors[sorted_indices[len(sorted_indices)//3:2*len(sorted_indices)//3]].tolist(),
                'foreground_colors': unique_colors[sorted_indices[2*len(sorted_indices)//3:]].tolist()
            }
            
            layer_logic['depth_layers'].append(layer_info)
        
        logger.info(f"🏗️ Layer analysis: Analyzed {len(frames)} frames for layer structure")
        return layer_logic
    
    def _extract_creative_rules(self, frames, color_logic, shape_logic, animation_logic, layer_logic) -> List[PixelArtRule]:
        """Combine all analysis into concrete creative rules"""
        all_rules = []
        
        # Add rules from each analysis type
        all_rules.extend(color_logic.get('harmony_rules', []))
        all_rules.extend(shape_logic.get('construction_patterns', []))
        all_rules.extend(animation_logic.get('timing_patterns', []))
        
        # Add meta-rules about the tutorial structure
        if frames:
            all_rules.append(PixelArtRule(
                rule_type="tutorial_frame_count",
                description=f"Tutorial demonstrates concept across {len(frames)} frames",
                pattern={'frame_count': len(frames), 'completeness_indicator': True},
                confidence=1.0,
                examples=[f"total_frames: {len(frames)}"],
                layer_context="tutorial_structure"
            ))
        
        logger.info(f"🎯 Extracted {len(all_rules)} total creative rules")
        return all_rules
    
    def _analyze_frame_progression(self, frames: List[np.ndarray], rules: List[PixelArtRule]) -> Dict:
        """Analyze how the tutorial progresses from start to finish"""
        progression = {
            'tutorial_phases': [],
            'concept_introduction': {},
            'technique_demonstration': {},
            'complexity_curve': []
        }
        
        # Divide tutorial into phases
        num_phases = min(5, len(frames) // 3) if len(frames) > 9 else 1
        phase_size = len(frames) // num_phases
        
        for phase in range(num_phases):
            start_frame = phase * phase_size
            end_frame = min((phase + 1) * phase_size, len(frames))
            
            phase_frames = frames[start_frame:end_frame]
            phase_analysis = {
                'phase': phase + 1,
                'frame_range': [start_frame, end_frame],
                'frame_count': len(phase_frames),
                'description': self._describe_tutorial_phase(phase + 1, num_phases),
                'key_concepts': self._identify_phase_concepts(phase_frames, rules)
            }
            
            progression['tutorial_phases'].append(phase_analysis)
        
        return progression
    
    def _describe_tutorial_phase(self, phase_num: int, total_phases: int) -> str:
        """Generate description for tutorial phase"""
        if total_phases == 1:
            return "Complete technique demonstration"
        elif phase_num == 1:
            return "Concept introduction and basic setup"
        elif phase_num == total_phases:
            return "Final refinement and completion"
        else:
            return f"Development phase {phase_num - 1}"
    
    def _identify_phase_concepts(self, phase_frames: List[np.ndarray], all_rules: List[PixelArtRule]) -> List[str]:
        """Identify key concepts being taught in this phase"""
        concepts = []
        
        # Simple heuristics based on frame properties
        if phase_frames:
            first_frame = phase_frames[0]
            last_frame = phase_frames[-1]
            
            # Check for significant changes
            diff = cv2.absdiff(first_frame, last_frame)
            change_amount = np.mean(diff)
            
            if change_amount > 20:
                concepts.append("significant_visual_development")
            else:
                concepts.append("refinement_and_detail")
        
        return concepts
    
    def _generate_procedural_steps(self, rules: List[PixelArtRule], progression: Dict) -> Dict:
        """Generate step-by-step instructions for recreating the technique"""
        instructions = {
            'setup_phase': [],
            'execution_steps': [],
            'refinement_phase': [],
            'validation_checks': []
        }
        
        # Setup phase instructions
        palette_rules = [r for r in rules if 'color' in r.rule_type]
        if palette_rules:
            instructions['setup_phase'].append({
                'step': 'establish_color_palette',
                'description': 'Set up the color palette based on extracted harmony rules',
                'parameters': {r.rule_type: r.pattern for r in palette_rules}
            })
        
        # Execution steps from progression analysis
        for phase_info in progression.get('tutorial_phases', []):
            instructions['execution_steps'].append({
                'step': f"phase_{phase_info['phase']}",
                'description': phase_info['description'],
                'frame_range': phase_info['frame_range'],
                'concepts': phase_info['key_concepts']
            })
        
        # Refinement phase
        animation_rules = [r for r in rules if 'animation' in r.rule_type]
        if animation_rules:
            instructions['refinement_phase'].append({
                'step': 'apply_animation_timing',
                'description': 'Apply timing and movement patterns',
                'parameters': {r.rule_type: r.pattern for r in animation_rules}
            })
        
        # Validation checks
        for rule in rules:
            if rule.confidence > 0.8:
                instructions['validation_checks'].append({
                    'check': rule.rule_type,
                    'description': f"Verify: {rule.description}",
                    'pattern': rule.pattern
                })
        
        return instructions
    
    def save_logic_mesh(self, logic_mesh: CreativeLogicMesh, output_path: Path):
        """Save the extracted logic mesh to JSON"""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Convert to serializable format
        mesh_dict = asdict(logic_mesh)
        
        with open(output_path, 'w') as f:
            json.dump(mesh_dict, f, indent=2, default=str)
        
        logger.info(f"💾 Saved logic mesh to: {output_path}")
    
    def visualize_logic_mesh(self, logic_mesh: CreativeLogicMesh, output_dir: Path):
        """Create visualizations of the extracted logic"""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Rule distribution chart
        rule_types = defaultdict(int)
        for rule in logic_mesh.extracted_rules:
            rule_types[rule.rule_type] += 1
        
        plt.figure(figsize=(12, 6))
        plt.bar(rule_types.keys(), rule_types.values())
        plt.title(f"Creative Rules Extracted from {logic_mesh.tutorial_name}")
        plt.xlabel("Rule Type")
        plt.ylabel("Count")
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(output_dir / f"{logic_mesh.tutorial_name}_rule_distribution.png")
        plt.close()
        
        # Confidence distribution
        confidences = [rule.confidence for rule in logic_mesh.extracted_rules]
        plt.figure(figsize=(10, 6))
        plt.hist(confidences, bins=10, alpha=0.7)
        plt.title(f"Rule Confidence Distribution - {logic_mesh.tutorial_name}")
        plt.xlabel("Confidence Score")
        plt.ylabel("Number of Rules")
        plt.savefig(output_dir / f"{logic_mesh.tutorial_name}_confidence_dist.png")
        plt.close()
        
        logger.info(f"📊 Saved visualizations to: {output_dir}")

def analyze_tutorial_directory(tutorial_dir: Path, output_dir: Path):
    """Analyze all tutorials in a directory"""
    analyzer = PixelArtAnalyzer()
    output_dir.mkdir(parents=True, exist_ok=True)
    
    gif_files = list(tutorial_dir.glob("*.gif"))
    logger.info(f"🎨 Found {len(gif_files)} tutorial GIFs to analyze")
    
    all_logic_meshes = []
    
    for gif_path in gif_files:
        try:
            logger.info(f"\n{'='*60}")
            logger.info(f"📚 Analyzing: {gif_path.name}")
            logger.info(f"{'='*60}")
            
            # Extract creative logic
            logic_mesh = analyzer.analyze_tutorial_gif(gif_path)
            all_logic_meshes.append(logic_mesh)
            
            # Save individual logic mesh
            mesh_output = output_dir / "logic_meshes" / f"{gif_path.stem}_logic.json"
            analyzer.save_logic_mesh(logic_mesh, mesh_output)
            
            # Create visualizations
            viz_output = output_dir / "visualizations" / gif_path.stem
            analyzer.visualize_logic_mesh(logic_mesh, viz_output)
            
            # Print summary
            print_logic_summary(logic_mesh)
            
        except Exception as e:
            logger.error(f"❌ Failed to analyze {gif_path.name}: {e}")
    
    # Create master index
    create_master_logic_index(all_logic_meshes, output_dir)
    
    logger.info(f"\n✅ Analysis complete! Processed {len(all_logic_meshes)} tutorials")
    logger.info(f"📁 Results saved to: {output_dir}")

def print_logic_summary(logic_mesh: CreativeLogicMesh):
    """Print a human-readable summary of extracted logic"""
    print(f"\n🎯 CREATIVE LOGIC SUMMARY: {logic_mesh.tutorial_name}")
    print(f"📖 Concept Focus: {logic_mesh.concept_focus}")
    print(f"🔍 Extracted Rules: {len(logic_mesh.extracted_rules)}")
    
    # Print high-confidence rules
    high_conf_rules = [r for r in logic_mesh.extracted_rules if r.confidence > 0.7]
    if high_conf_rules:
        print(f"\n🌟 HIGH-CONFIDENCE RULES ({len(high_conf_rules)}):")
        for rule in high_conf_rules:
            print(f"   • {rule.rule_type}: {rule.description}")
    
    # Print procedural steps
    steps = logic_mesh.procedural_instructions.get('execution_steps', [])
    if steps:
        print(f"\n🛠️  PROCEDURAL STEPS ({len(steps)}):")
        for i, step in enumerate(steps, 1):
            print(f"   {i}. {step['description']}")
    
    print(f"{'='*60}")

def create_master_logic_index(logic_meshes: List[CreativeLogicMesh], output_dir: Path):
    """Create a master index of all extracted logic patterns"""
    index = {
        'total_tutorials': len(logic_meshes),
        'concept_distribution': defaultdict(int),
        'common_rule_types': defaultdict(int),
        'tutorial_index': []
    }
    
    for mesh in logic_meshes:
        index['concept_distribution'][mesh.concept_focus] += 1
        
        for rule in mesh.extracted_rules:
            index['common_rule_types'][rule.rule_type] += 1
        
        index['tutorial_index'].append({
            'name': mesh.tutorial_name,
            'concept': mesh.concept_focus,
            'rule_count': len(mesh.extracted_rules),
            'high_confidence_rules': len([r for r in mesh.extracted_rules if r.confidence > 0.8])
        })
    
    # Convert defaultdicts to regular dicts for JSON serialization
    index['concept_distribution'] = dict(index['concept_distribution'])
    index['common_rule_types'] = dict(index['common_rule_types'])
    
    # Save master index
    with open(output_dir / 'master_logic_index.json', 'w') as f:
        json.dump(index, f, indent=2)
    
    logger.info(f"📋 Created master index with {len(logic_meshes)} tutorials")

if __name__ == "__main__":
    # Example usage
    tutorial_dir = Path("training_gifs/06_tutorials_docs")
    output_dir = Path("extracted_pixel_art_logic")
    
    if tutorial_dir.exists():
        analyze_tutorial_directory(tutorial_dir, output_dir)
    else:
        logger.error(f"Tutorial directory not found: {tutorial_dir}")