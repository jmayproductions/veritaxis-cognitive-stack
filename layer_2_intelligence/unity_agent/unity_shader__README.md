# Unity Shader Systems - Module #184

Comprehensive shader, material, and post-processing systems for Unity game development.

## 📦 Overview

Module #184 provides 15 complete shader and rendering systems organized into 5 categories:

### **Shader Graph Systems** (2 systems)
- **ShaderGraphBuilder** - Visual shader graph creation with node-based programming
- **ShaderNodeLibrary** - Library of common shader nodes (input, math, UV, utility nodes)

### **Material Systems** (3 systems)
- **MaterialManager** - Central material management with presets and pooling
- **MaterialPresets** - Material templates (PBR, toon, water, glass, hologram, dissolve)
- **MaterialPropertyAnimator** - Animate material properties (color, float, vector) over time

### **Post-Processing Systems** (3 systems)
- **PostProcessingManager** - Post-processing effects (bloom, DOF, motion blur, color grading)
- **CameraEffects** - Cinematic camera effects (shake, zoom, punch zoom, slow-motion)
- **ScreenEffects** - Screen-space effects (fades, overlays, flashes, vignette)

### **Shader Variant Systems** (2 systems)
- **ShaderVariantManager** - Shader compilation, keyword management, variant optimization
- **ShaderQualityManager** - Quality level management with auto-adjustment based on performance

### **Render Feature Systems** (3 systems)
- **CustomRenderFeature** - Custom URP render feature template
- **OutlineRenderFeature** - Object outline rendering for URP
- **ToonRenderFeature** - Cel-shading/toon shading implementation

## 🚀 Quick Start

### Generate All Systems

```bash
python shader_engine.py --generate
```

This creates all 15 C# systems in the `Generated_Shader_Systems/` directory.

### List Available Systems

```bash
python shader_engine.py --list
```

## 📚 System Documentation

### 1. ShaderGraphBuilder

Programmatic shader graph creation with visual node-based programming.

**Features:**
- Node-based shader creation
- Pre-built shader templates (PBR, toon, water, glass, dissolve)
- Node connection system
- Shader export

**Example:**
```csharp
ShaderGraphBuilder builder = gameObject.AddComponent<ShaderGraphBuilder>();
builder.shaderName = "MyCustomShader";

// Create PBR shader
builder.CreatePBRShader();

// Export shader
builder.ExportShaderGraph();
```

**Shader Presets:**
- **PBR Shader**: Metallic workflow with base color, metallic, smoothness, normal map
- **Toon Shader**: Cel-shading with posterize effect
- **Water Shader**: Animated waves with reflections and Fresnel
- **Glass Shader**: Refraction with IOR control
- **Dissolve Shader**: Texture-based dissolve with edge glow

---

### 2. MaterialManager

Central material management system with presets and runtime modification.

**Features:**
- Material preset library
- Material pooling for performance
- Runtime material creation
- Property animation
- Batch material updates

**Example:**
```csharp
// Get material from preset
Material mat = MaterialManager.Instance.GetMaterial("MetalPreset");

// Create material instance for runtime modification
Material instanceMat = MaterialManager.Instance.GetMaterialInstance("MetalPreset");

// Apply material to renderer
MaterialManager.Instance.ApplyMaterial(renderer, "MetalPreset", useInstance: true);

// Animate material property
MaterialManager.Instance.AnimateMaterialProperty(mat, "_Metallic", 1.0f, duration: 2f);

// Animate material color
MaterialManager.Instance.AnimateMaterialColor(mat, "_Color", Color.red, duration: 1f);

// Create PBR material at runtime
Material metal = MaterialManager.Instance.CreatePBRMaterial(
    albedo: Color.gray,
    metallic: 1.0f,
    smoothness: 0.9f
);

// Create emissive material
Material glow = MaterialManager.Instance.CreateEmissiveMaterial(
    emissionColor: Color.cyan,
    intensity: 2.0f
);
```

---

### 3. MaterialPresets

Material preset templates for common material types.

**Available Presets:**
- **Metal**: High metallic, high smoothness
- **Plastic**: Low metallic, medium smoothness
- **Wood**: Low metallic, low smoothness with texture maps
- **Stone**: Low metallic, low smoothness with roughness
- **Emissive**: Glowing materials with HDR emission
- **Transparent**: Alpha-blended materials
- **Hologram**: Sci-fi hologram effect with scan lines
- **Dissolve**: Dissolve effect with edge glow

**Example:**
```csharp
// Create metal material
Material metal = MaterialPresets.CreateMetalMaterial(tint: Color.gray);

// Create plastic material
Material plastic = MaterialPresets.CreatePlasticMaterial(color: Color.red);

// Create hologram
Material hologram = MaterialPresets.CreateHologramMaterial(
    hologramColor: Color.cyan,
    rimPower: 3.0f
);

// Create transparent glass
Material glass = MaterialPresets.CreateTransparentMaterial(
    color: new Color(0.9f, 0.9f, 1.0f),
    alpha: 0.3f
);
```

---

### 4. MaterialPropertyAnimator

Animates material properties over time with animation curves.

**Supported Property Types:**
- Float properties
- Color properties
- Vector properties

**Animation Types:**
- **Once**: Play animation once
- **Loop**: Loop continuously
- **PingPong**: Play forward then backward

**Example:**
```csharp
MaterialPropertyAnimator animator = gameObject.AddComponent<MaterialPropertyAnimator>();
animator.targetRenderer = GetComponent<Renderer>();
animator.propertyName = "_Metallic";
animator.propertyType = MaterialPropertyAnimator.PropertyType.Float;
animator.floatStart = 0f;
animator.floatEnd = 1f;
animator.duration = 2f;
animator.animationType = MaterialPropertyAnimator.AnimationType.PingPong;
animator.playOnStart = true;

// Or control programmatically
animator.Play();
animator.Stop();
animator.SetTime(0.5f); // Set to 50% through animation
```

---

### 5. PostProcessingManager

Post-processing effects manager for Unity Post Processing Stack V2.

**Supported Effects:**
- **Bloom**: Glow effect with intensity and threshold control
- **Chromatic Aberration**: Color fringing effect
- **Vignette**: Darken edges effect
- **Motion Blur**: Camera motion blur
- **Depth of Field**: Focus blur effect
- **Color Grading**: Temperature, tint, color filter

**Example:**
```csharp
// Enable bloom
PostProcessingManager.Instance.EnableBloom(intensity: 5f, threshold: 1f);

// Animate bloom
PostProcessingManager.Instance.AnimateBloom(targetIntensity: 10f, duration: 2f);

// Enable chromatic aberration
PostProcessingManager.Instance.EnableChromaticAberration(intensity: 0.3f);

// Enable vignette
PostProcessingManager.Instance.EnableVignette(intensity: 0.5f, color: Color.black);

// Enable depth of field
PostProcessingManager.Instance.EnableDepthOfField(
    focusDistance: 10f,
    aperture: 5.6f,
    focalLength: 50f
);

// Color grading
PostProcessingManager.Instance.SetTemperature(10f); // Warmer
PostProcessingManager.Instance.SetColorFilter(new Color(1f, 0.8f, 0.8f)); // Red tint

// Fade to black
PostProcessingManager.Instance.FadeToColor(Color.black, duration: 2f);

// Damage effect (red vignette flash)
PostProcessingManager.Instance.DamageEffect(duration: 0.3f);

// Heal effect (green bloom flash)
PostProcessingManager.Instance.HealEffect(duration: 0.5f);
```

---

### 6. CameraEffects

Cinematic camera effects for enhanced gameplay feel.

**Features:**
- **Camera Shake**: Intensity-based shake with decay
- **Zoom**: Smooth FOV transitions
- **Punch Zoom**: Quick zoom in/out effect
- **Hit Stop**: Freeze frame effect
- **Slow Motion**: Time scale manipulation

**Example:**
```csharp
CameraEffects cameraFX = Camera.main.GetComponent<CameraEffects>();

// Camera shake (explosion, impact)
cameraFX.Shake(intensity: 0.5f, duration: 0.3f);

// Zoom in
cameraFX.ZoomTo(targetFOV: 30f, duration: 1f);

// Reset to default FOV
cameraFX.ResetCamera(duration: 0.5f);

// Punch zoom (hit impact)
cameraFX.PunchZoom(intensity: 10f, duration: 0.2f);

// Hit stop (freeze frame on critical hit)
cameraFX.HitStop(duration: 0.1f);

// Slow motion
cameraFX.SlowMotion(timeScale: 0.5f, duration: 2f);
```

---

### 7. ScreenEffects

Screen-space visual effects using UI canvas overlays.

**Features:**
- **Fades**: Fade to/from black, white, or custom colors
- **Flashes**: Quick color flashes
- **Screen Shake**: Canvas-based screen shake
- **Vignette**: Edge darkening effect

**Example:**
```csharp
// Fade to black (scene transition)
ScreenEffects.Instance.FadeToBlack(duration: 1f);

// Fade from black
ScreenEffects.Instance.FadeFromBlack(duration: 1f);

// Fade to white (death effect)
ScreenEffects.Instance.FadeToWhite(duration: 2f);

// Custom color fade
ScreenEffects.Instance.FadeToColor(Color.red, duration: 1f);

// Flash screen (lightning, explosion)
ScreenEffects.Instance.Flash(Color.white, duration: 0.2f);

// Screen shake
ScreenEffects.Instance.ShakeScreen(intensity: 20f, duration: 0.5f);
```

---

### 8. ShaderVariantManager

Shader variant management for optimization and compilation control.

**Features:**
- Shader warmup to prevent runtime stutters
- Global keyword management
- Local (per-material) keyword management
- Shader LOD control
- Shader complexity analysis

**Example:**
```csharp
ShaderVariantManager manager = GetComponent<ShaderVariantManager>();

// Warmup shaders (call at startup)
manager.WarmupShaders();

// Enable global keyword (affects all shaders)
manager.EnableGlobalKeyword("_NORMALMAP");
manager.DisableGlobalKeyword("_PARALLAXMAP");

// Enable local keyword (per-material)
manager.EnableLocalKeyword(material, "_EMISSION");

// Set shader LOD
manager.SetShaderLOD(shader, lod: 300);
manager.SetGlobalShaderLOD(lod: 200); // For all shaders

// Analyze shader complexity
manager.AnalyzeShader(shader); // Logs render queue, pass count, keywords
```

---

### 9. ShaderQualityManager

Manages shader quality levels with automatic performance-based adjustment.

**Quality Levels:**
- **Low**: Shader LOD 100, 1 pixel light, no shadows
- **Medium**: Shader LOD 200, 2 pixel lights, hard shadows
- **High**: Shader LOD 300, 4 pixel lights, soft shadows
- **Ultra**: Shader LOD 600, 8 pixel lights, all effects

**Features:**
- Manual quality control
- Auto-adjustment based on FPS
- Platform-specific defaults
- Per-level keyword configuration

**Example:**
```csharp
ShaderQualityManager qualityMgr = GetComponent<ShaderQualityManager>();

// Set quality manually
qualityMgr.ApplyQualityLevel(ShaderQualityManager.QualityLevel.High);

// Enable auto-adjustment
qualityMgr.autoAdjustQuality = true;
qualityMgr.targetFrameRate = 60f; // Target 60 FPS

// Set quality for current platform
qualityMgr.SetQualityForPlatform(); // Auto-detects mobile, PC, WebGL
```

---

### 10. CustomRenderFeature (URP)

Template for creating custom render features in Universal Render Pipeline.

**Features:**
- Custom render pass template
- Material-based effects
- Render pass event control
- Layer mask filtering

**Example (Usage in URP Renderer Asset):**
1. Add CustomRenderFeature to URP Renderer Asset
2. Assign effect material
3. Configure render pass event
4. Set layer mask for filtering

---

### 11. OutlineRenderFeature (URP)

Object outline rendering for URP using edge detection or stencil buffer.

**Features:**
- Configurable outline color
- Adjustable outline width
- Layer mask filtering
- Render pass event control

**Example (Usage in URP Renderer Asset):**
1. Add OutlineRenderFeature to URP Renderer Asset
2. Assign outline material (or use default)
3. Set outline color and width
4. Configure layer mask for objects to outline

---

### 12. ToonRenderFeature (URP)

Cel-shading/toon shading implementation for URP.

**Features:**
- Configurable cel-shading bands (2-10)
- Custom shadow and highlight colors
- Shadow threshold control
- Optional outline rendering

**Example (Usage in URP Renderer Asset):**
1. Add ToonRenderFeature to URP Renderer Asset
2. Assign toon material
3. Configure cel-shading parameters:
   - Bands: Number of shading steps (4 = classic cel-shading)
   - Shadow/Highlight colors
   - Shadow threshold
4. Enable/disable outline

---

## 🎨 Shader Graph Presets

### PBR Shader (Metallic Workflow)
- Base Color input
- Metallic slider
- Smoothness slider
- Normal map support
- Standard PBR lighting

### Toon Shader (Cel-Shading)
- Base color
- Light direction
- N dot L calculation
- Posterize node for cel bands
- Flat shading appearance

### Water Shader
- Animated waves (sine wave)
- Normal distortion
- Fresnel for edge glow
- Reflection probe sampling
- Transparency support

### Glass Shader
- Scene color for refraction
- Normal distortion
- Refraction with IOR (1.45 for glass)
- Fresnel for edge reflection
- High smoothness

### Dissolve Shader
- Base texture
- Dissolve texture (noise)
- Dissolve amount (animated)
- Edge color glow
- Edge width control

---

## 🔧 Material Presets

### PBR Materials
- **Metal**: Metallic = 1.0, Smoothness = 0.9
- **Plastic**: Metallic = 0.0, Smoothness = 0.6
- **Wood**: Metallic = 0.0, Smoothness = 0.3, requires textures
- **Stone**: Metallic = 0.0, Smoothness = 0.2, requires textures

### Special Materials
- **Emissive**: HDR emission with intensity control
- **Transparent**: Alpha blending with configurable alpha
- **Hologram**: Transparent with emission, rim lighting
- **Dissolve**: Texture-based cutoff with edge glow

---

## 📊 Performance Optimization

### Material Pooling
MaterialManager uses object pooling to reduce garbage collection:
- Pre-allocate materials at startup
- Reuse materials instead of creating new ones
- Configurable pool size (default: 50)

### Shader Variants
ShaderVariantManager reduces runtime compilation:
- Warmup shaders at startup
- Strip unused variants
- Manage keywords efficiently

### Quality Levels
ShaderQualityManager optimizes for different hardware:
- Automatic quality adjustment based on FPS
- Platform-specific defaults
- Progressive quality scaling

---

## 🎮 Integration Examples

### Complete Material System Setup

```csharp
// 1. Initialize MaterialManager
MaterialManager.Instance.presets = new MaterialManager.MaterialPreset[]
{
    new MaterialManager.MaterialPreset
    {
        presetName = "Metal",
        material = Resources.Load<Material>("Materials/Metal"),
        type = MaterialManager.MaterialType.PBR
    },
    new MaterialManager.MaterialPreset
    {
        presetName = "Hologram",
        material = Resources.Load<Material>("Materials/Hologram"),
        type = MaterialManager.MaterialType.Hologram
    }
};

// 2. Apply materials to objects
MaterialManager.Instance.ApplyMaterial(renderer, "Metal", useInstance: true);

// 3. Animate material properties
MaterialManager.Instance.AnimateMaterialColor(
    renderer.material,
    "_EmissionColor",
    Color.cyan * 5f,
    duration: 2f
);
```

### Complete Post-Processing Setup

```csharp
// 1. Setup post-processing on camera
PostProcessingManager ppManager = Camera.main.gameObject.AddComponent<PostProcessingManager>();

// 2. Configure effects
ppManager.EnableBloom(intensity: 3f, threshold: 1f);
ppManager.EnableVignette(intensity: 0.3f, color: Color.black);

// 3. Add camera effects
CameraEffects cameraFX = Camera.main.gameObject.AddComponent<CameraEffects>();

// 4. Setup screen effects
GameObject screenFX = new GameObject("ScreenEffects");
ScreenEffects.Instance.Initialize();

// 5. Apply effects in gameplay
void OnPlayerHit()
{
    cameraFX.Shake(0.5f, 0.3f);
    ppManager.DamageEffect(0.3f);
    ScreenEffects.Instance.Flash(Color.red, 0.2f);
}
```

### Shader Quality Management

```csharp
// Setup quality manager
ShaderQualityManager qualityMgr = gameObject.AddComponent<ShaderQualityManager>();
qualityMgr.autoAdjustQuality = true;
qualityMgr.targetFrameRate = 60f;

// Set initial quality based on platform
qualityMgr.SetQualityForPlatform();

// Monitor performance
void Update()
{
    // Quality automatically adjusts to maintain target FPS
    // Manual override if needed:
    if (Input.GetKeyDown(KeyCode.F1))
        qualityMgr.ApplyQualityLevel(ShaderQualityManager.QualityLevel.Low);
    if (Input.GetKeyDown(KeyCode.F2))
        qualityMgr.ApplyQualityLevel(ShaderQualityManager.QualityLevel.High);
}
```

---

## 📦 Package Requirements

### Required
- Unity 2019.3+ (for URP render features)
- C# 7.3+

### Optional (Enhanced Features)
- **Universal Render Pipeline (URP)**: For custom render features
- **Post Processing Stack V2**: For post-processing effects
- **Shader Graph Package**: For visual shader authoring

### Installation
```
// Via Package Manager (URP)
Window > Package Manager > Universal RP > Install

// Via Package Manager (Post Processing)
Window > Package Manager > Post Processing > Install

// Via Package Manager (Shader Graph)
Window > Package Manager > Shader Graph > Install
```

---

## 🎯 Use Cases

### Action Games
- Camera shake on impacts
- Screen flash on damage
- Slow-motion on critical hits
- Dissolve effects on enemy death

### RPG Games
- Material quality based on graphics settings
- Emissive materials for magic effects
- Hologram materials for UI projections
- Toon shading for stylized look

### Racing Games
- Motion blur for speed sensation
- Depth of field for cinematic replays
- Screen effects for boosts/nitro
- Quality auto-adjustment for performance

### Horror Games
- Vignette for tension
- Chromatic aberration for disorientation
- Screen fades for jump scares
- Low quality shaders for atmosphere

---

## 📈 Module Statistics

- **Total Systems**: 15
- **Shader Graph Systems**: 2
- **Material Systems**: 3
- **Post-Processing Systems**: 3
- **Shader Variant Systems**: 2
- **Render Feature Systems**: 3
- **Shader Presets**: 5 (PBR, toon, water, glass, dissolve)
- **Material Presets**: 8 (metal, plastic, wood, stone, emissive, transparent, hologram, dissolve)
- **Lines of Code**: ~3000+

---

## 🔗 Integration with Other Modules

### Complements
- **Module #170 (unity_ui)**: Screen effects integrate with UI systems
- **Module #177 (unity_combat)**: Post-processing for combat feedback
- **Module #180 (unity_physics)**: Material presets for physics objects
- **Module #182 (unity_audio)**: Sync visual effects with audio

### Enhances
- **Module #179 (unity_procedural)**: Materials for procedurally generated content
- **Module #178 (unity_ai)**: Visual effects for AI feedback
- **Module #183 (unity_input)**: Screen shake on input events

---

## 🚀 Getting Started

1. **Generate Systems**:
   ```bash
   python shader_engine.py --generate
   ```

2. **Import to Unity**: Copy generated `.cs` files to your Unity project's `Scripts/` folder

3. **Setup Material Manager**:
   - Create empty GameObject named "MaterialManager"
   - Attach `MaterialManager` component
   - Configure material presets in inspector

4. **Setup Post-Processing**:
   - Install Post Processing Stack V2 package
   - Attach `PostProcessingManager` to camera
   - Create post-processing profile
   - Assign profile to manager

5. **Setup Camera Effects**:
   - Attach `CameraEffects` to main camera
   - Configure default FOV

6. **Setup Screen Effects**:
   - Create empty GameObject named "ScreenEffects"
   - Attach `ScreenEffects` component
   - Canvas auto-creates on initialization

7. **Setup Quality Management**:
   - Create empty GameObject named "ShaderQualityManager"
   - Attach `ShaderQualityManager` component
   - Configure quality levels
   - Enable auto-adjustment if desired

8. **Use in Gameplay**:
   ```csharp
   // Camera shake on explosion
   CameraEffects.Shake(0.8f, 0.5f);
   
   // Flash screen on damage
   ScreenEffects.Instance.Flash(Color.red, 0.2f);
   
   // Bloom effect on power-up
   PostProcessingManager.Instance.AnimateBloom(10f, 1f);
   ```

---

## 📝 Notes

- Post-processing features require Post Processing Stack V2 package
- Render features require Universal Render Pipeline
- Shader Graph builder is a template; actual ShaderGraph asset creation requires Unity's ShaderGraph API
- Material pooling reduces GC allocations
- Quality auto-adjustment monitors FPS and adjusts settings dynamically

---

## 🎓 Advanced Topics

### Custom Shader Graph Nodes
Extend `ShaderNodeLibrary` with custom node definitions:
```csharp
NodeDefinition customNode = new NodeDefinition
{
    nodeName = "CustomEffect",
    category = "Custom",
    description = "My custom shader effect"
};
library.nodes.Add(customNode);
```

### Custom Material Presets
Create custom material types in `MaterialPresets`:
```csharp
public static Material CreateCustomMaterial(/* params */)
{
    Material mat = new Material(Shader.Find("Custom/MyShader"));
    // Configure material properties
    return mat;
}
```

### Custom Post-Processing Effects
Extend `PostProcessingManager` with additional effects:
```csharp
public void EnableCustomEffect(float intensity)
{
    // Access post-processing profile
    // Enable custom effect
}
```

---

**Module #184 - Unity Shader Systems**  
*Complete shader, material, and post-processing solution for Unity*

Generated by Unity Shader System Engine
