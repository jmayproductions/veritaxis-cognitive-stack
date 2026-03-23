"""
Unity Shader System Engine - Module #184
Main engine for generating shader, material, and post-processing systems
"""

import os
import sys
from pathlib import Path

# Add generators to path
sys.path.insert(0, str(Path(__file__).parent / 'generators'))

from generators.shader_graph import ShaderGraphGenerator
from generators.material_systems import MaterialSystemGenerator
from generators.postprocessing import PostProcessingGenerator
from generators.shader_variants import ShaderVariantGenerator
from generators.render_features import RenderFeatureGenerator


class ShaderEngine:
    """
    Unity Shader System Engine
    
    Generates 15 shader and material systems:
    - Shader Graph Builder (2 systems)
    - Material Management (3 systems)
    - Post-Processing (3 systems)
    - Shader Variants (2 systems)
    - Render Features (3 systems)
    """
    
    def __init__(self, output_dir='Generated_Shader_Systems'):
        self.output_dir = output_dir
        self.generators = {
            'Shader Graph': ShaderGraphGenerator,
            'Material Systems': MaterialSystemGenerator,
            'Post-Processing': PostProcessingGenerator,
            'Shader Variants': ShaderVariantGenerator,
            'Render Features': RenderFeatureGenerator,
        }
    
    def generate_all(self):
        """Generate all shader systems"""
        print("=" * 70)
        print("UNITY SHADER SYSTEM ENGINE - MODULE #184")
        print("=" * 70)
        print()
        
        # Create output directory
        os.makedirs(self.output_dir, exist_ok=True)
        
        all_systems = {}
        total_systems = 0
        
        # Generate from each generator
        for category, generator_class in self.generators.items():
            print(f"Generating {category}...")
            systems = generator_class.generate_all()
            
            for filename, code in systems.items():
                filepath = os.path.join(self.output_dir, filename)
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(code)
                all_systems[filename] = code
                total_systems += 1
                print(f"  ✓ {filename}")
            
            print()
        
        # Generate summary
        self._generate_summary(all_systems)
        
        print("=" * 70)
        print(f"✓ Successfully generated {total_systems} shader systems")
        print(f"✓ Output directory: {self.output_dir}")
        print("=" * 70)
        
        return all_systems
    
    def _generate_summary(self, systems):
        """Generate summary documentation"""
        summary = """# Unity Shader Systems - Generation Summary

## Module #184: Unity Shader Systems

### Generated Systems ({})

""".format(len(systems))
        
        # Group by category
        categories = {
            'Shader Graph Systems': [],
            'Material Systems': [],
            'Post-Processing Systems': [],
            'Shader Variant Systems': [],
            'Render Feature Systems': [],
        }
        
        for filename in sorted(systems.keys()):
            if 'Shader' in filename and 'Graph' in filename:
                categories['Shader Graph Systems'].append(filename)
            elif 'Material' in filename:
                categories['Material Systems'].append(filename)
            elif 'Post' in filename or 'Camera' in filename or 'Screen' in filename:
                categories['Post-Processing Systems'].append(filename)
            elif 'Variant' in filename or 'Quality' in filename:
                categories['Shader Variant Systems'].append(filename)
            elif 'Render' in filename or 'Outline' in filename or 'Toon' in filename:
                categories['Render Feature Systems'].append(filename)
        
        for category, files in categories.items():
            if files:
                summary += f"\n#### {category}\n\n"
                for filename in files:
                    summary += f"- {filename}\n"
        
        summary += """
## System Descriptions

### Shader Graph Systems
- **ShaderGraphBuilder**: Visual shader graph creation with node-based programming
- **ShaderNodeLibrary**: Library of common shader nodes and their properties

### Material Systems
- **MaterialManager**: Central material management with presets and pooling
- **MaterialPresets**: Material templates (PBR, toon, water, glass, hologram)
- **MaterialPropertyAnimator**: Animates material properties over time

### Post-Processing Systems
- **PostProcessingManager**: Post-processing effects (bloom, DOF, color grading)
- **CameraEffects**: Camera shake, zoom, slow-motion effects
- **ScreenEffects**: Screen-space effects (fades, overlays, flashes)

### Shader Variant Systems
- **ShaderVariantManager**: Shader compilation and variant optimization
- **ShaderQualityManager**: Quality level management with auto-adjustment

### Render Feature Systems
- **CustomRenderFeature**: Custom URP render feature template
- **OutlineRenderFeature**: Object outline rendering
- **ToonRenderFeature**: Cel-shading/toon shading implementation

## Quick Start

1. **Import Systems**: Copy generated .cs files to your Unity project's Scripts folder
2. **Setup Materials**: Use MaterialManager to create and manage materials
3. **Configure Post-Processing**: Attach PostProcessingManager to your camera
4. **Add Render Features**: Add custom render features to URP renderer asset

## Usage Examples

### Create PBR Material
```csharp
Material metalMaterial = MaterialManager.Instance.CreatePBRMaterial(
    albedo: Color.gray,
    metallic: 1.0f,
    smoothness: 0.9f
);
```

### Apply Post-Processing Effect
```csharp
PostProcessingManager.Instance.EnableBloom(intensity: 5f, threshold: 1f);
PostProcessingManager.Instance.AnimateBloom(targetIntensity: 10f, duration: 2f);
```

### Camera Shake
```csharp
CameraEffects cameraFX = Camera.main.GetComponent<CameraEffects>();
cameraFX.Shake(intensity: 0.5f, duration: 0.3f);
```

### Shader Quality Management
```csharp
ShaderQualityManager qualityMgr = GetComponent<ShaderQualityManager>();
qualityMgr.ApplyQualityLevel(ShaderQualityManager.QualityLevel.High);
```

## Features

### ✅ Shader Graph
- Visual shader creation
- Node-based programming
- PBR, toon, water, glass presets
- Dissolve effects

### ✅ Material Management
- Material pooling
- Runtime material creation
- Property animation
- Preset templates

### ✅ Post-Processing
- Bloom, vignette, chromatic aberration
- Depth of field
- Motion blur
- Color grading
- Camera effects (shake, zoom)
- Screen effects (fades, flashes)

### ✅ Shader Optimization
- Variant management
- Quality levels
- Auto-adjustment based on performance
- Keyword management

### ✅ Custom Rendering
- URP render features
- Outline rendering
- Toon/cel-shading
- Custom render passes

## Integration

Works with:
- Unity Standard Render Pipeline
- Universal Render Pipeline (URP)
- Post Processing Stack V2
- Shader Graph package

## Module Stats

- **Total Systems**: 15
- **Total Files**: {}
- **Lines of Code**: ~3000+
- **Module Number**: #184

---

Generated by Unity Shader System Engine - Module #184
""".format(len(systems))
        
        # Write summary
        summary_path = os.path.join(self.output_dir, 'GENERATION_SUMMARY.md')
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write(summary)
        
        print(f"  ✓ GENERATION_SUMMARY.md")
    
    def list_systems(self):
        """List all available systems"""
        print("\n" + "=" * 70)
        print("UNITY SHADER SYSTEMS - MODULE #184")
        print("=" * 70)
        
        print("\n📊 Available System Categories:\n")
        
        systems_info = {
            'Shader Graph Systems': [
                'ShaderGraphBuilder - Visual shader graph creation',
                'ShaderNodeLibrary - Common shader node library',
            ],
            'Material Systems': [
                'MaterialManager - Material management and pooling',
                'MaterialPresets - PBR/toon/water/glass templates',
                'MaterialPropertyAnimator - Animate material properties',
            ],
            'Post-Processing Systems': [
                'PostProcessingManager - Bloom, DOF, color grading',
                'CameraEffects - Camera shake, zoom, slow-motion',
                'ScreenEffects - Fades, overlays, flashes',
            ],
            'Shader Variant Systems': [
                'ShaderVariantManager - Variant optimization',
                'ShaderQualityManager - Quality level management',
            ],
            'Render Feature Systems': [
                'CustomRenderFeature - URP custom render feature',
                'OutlineRenderFeature - Object outlines',
                'ToonRenderFeature - Cel-shading',
            ],
        }
        
        for category, systems in systems_info.items():
            print(f"🔷 {category}")
            for system in systems:
                print(f"   • {system}")
            print()
        
        print("=" * 70)
        print("Total: 15 shader systems")
        print("=" * 70)


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Unity Shader System Engine - Module #184')
    parser.add_argument('--generate', action='store_true', help='Generate all shader systems')
    parser.add_argument('--list', action='store_true', help='List available systems')
    parser.add_argument('--output', type=str, default='Generated_Shader_Systems', 
                       help='Output directory (default: Generated_Shader_Systems)')
    
    args = parser.parse_args()
    
    engine = ShaderEngine(output_dir=args.output)
    
    if args.list:
        engine.list_systems()
    elif args.generate:
        engine.generate_all()
    else:
        # Default: generate all
        engine.generate_all()


if __name__ == '__main__':
    main()
