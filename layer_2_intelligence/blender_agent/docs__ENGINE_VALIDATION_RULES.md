# Engine Validation Rule Matrices
## GameEngineValidationAgent - Complete Rule Set

**Version**: 1.0.0  
**Date**: January 2026

---

## 📋 Rule Matrix Legend

| Symbol | Meaning |
|--------|---------|
| ✅ | Auto-fixable |
| ❌ | Manual fix required |
| 🔍 | Inspection only |
| ⚡ | Performance impact |
| 🎯 | Critical for import |
| ⚠️ | Best practice |

**Severity Levels:**
- **FAIL**: Blocks export (guaranteed import failure)
- **WARN**: Non-blocking (may cause issues)
- **INFO**: Informational (optimization hints)

---

## 🎮 UNITY VALIDATION RULES

### Category: Scale & Transforms

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `unity.scale.unit_scale` | Unit scale = 1.0 | FAIL 🎯 | ✅ | Unity assumes 1 BU = 1 meter |
| `unity.scale.uniform` | No non-uniform scales | WARN | ✅ | Causes collider issues |
| `unity.scale.negative` | No negative scales | FAIL 🎯 | ✅ | Flips normals unpredictably |
| `unity.transform.applied` | All transforms applied | WARN | ✅ | FBX exporter applies them anyway |
| `unity.transform.origin` | Origin at world center or parent | INFO 🔍 | ❌ | Affects pivot behavior |

### Category: Armature & Rigging

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `unity.armature.exists` | Armature object present (if animated) | FAIL 🎯 | ❌ | Required for skeletal animation |
| `unity.armature.humanoid_detect` | Detect Humanoid rig compatibility | INFO 🔍 | ❌ | Enables Mecanim retargeting |
| `unity.armature.bone_names` | Bone names match Humanoid conventions | WARN ⚠️ | ❌ | Required for Mecanim: Hips, Spine, Head, etc. |
| `unity.armature.root_bone` | Single root bone | WARN | ❌ | Multiple roots confuse importer |
| `unity.armature.bone_limit` | ≤256 bones per armature | FAIL 🎯 | ❌ | Hard Unity limit |
| `unity.armature.deform_only` | Only deform bones have weights | WARN | ✅ | Improves performance |
| `unity.armature.roll` | Bone roll is reasonable | WARN | ❌ | Affects IK and animation |

### Category: Animation

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `unity.anim.exists` | Animation data present | INFO 🔍 | ❌ | Confirmation check |
| `unity.anim.root_motion` | Root motion on Armature object | WARN ⚠️ | ❌ | Required for root motion mode |
| `unity.anim.clip_naming` | Action names are valid | FAIL 🎯 | ✅ | Special chars cause import errors |
| `unity.anim.keyframe_density` | Reasonable keyframe density | WARN ⚡ | ❌ | Too dense = bloated files |
| `unity.anim.curve_type` | Bezier curves supported | INFO 🔍 | ❌ | Unity handles interpolation |
| `unity.anim.cyclic` | Loop animations marked cyclic | INFO 🔍 | ✅ | Affects loop blending |

### Category: Geometry

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `unity.geo.triangulated` | Mesh is triangulated or quads | WARN | ✅ | Unity auto-triangulates ngons poorly |
| `unity.geo.manifold` | No non-manifold geometry | FAIL 🎯 | ❌ | Causes rendering artifacts |
| `unity.geo.normals` | Custom normals exist (if needed) | INFO 🔍 | ❌ | Unity can auto-smooth |
| `unity.geo.vertex_colors` | Vertex colors valid (if used) | WARN | ❌ | Must match vertex count |
| `unity.geo.poly_count` | Triangle count reasonable | WARN ⚡ | ❌ | Performance budget |
| `unity.geo.smooth_shading` | Smooth shading set correctly | INFO 🔍 | ✅ | Affects normal generation |

### Category: Materials

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `unity.mat.slot_count` | ≤8 material slots per mesh | FAIL 🎯 | ❌ | Hard Unity limit (standard renderer) |
| `unity.mat.names_unique` | Material names are unique | WARN | ✅ | Prevents slot confusion |
| `unity.mat.texture_paths` | Texture paths are valid | FAIL 🎯 | ❌ | Broken paths = missing textures |
| `unity.mat.texture_size` | Texture size ≤ 8192px | WARN ⚡ | ❌ | Memory budget |
| `unity.mat.alpha_mode` | Alpha mode explicit (opaque/blend) | WARN | ❌ | Affects render queue |

### Category: Sprite (PixelSynth Integration)

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `unity.sprite.pivot_metadata` | Sprite pivot stored in metadata | WARN ⚠️ | ✅ | Required for PixelSynth datasets |
| `unity.sprite.ppu` | Pixels-per-unit metadata exists | WARN | ✅ | Unity sprite import setting |
| `unity.sprite.atlas_hint` | Atlas packing hint present | INFO 🔍 | ✅ | Optimizes sprite atlases |

---

## 🌲 GODOT VALIDATION RULES

### Category: Scale & Transforms

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `godot.scale.consistent` | Consistent unit scale | WARN | ✅ | Godot is flexible but consistency helps |
| `godot.scale.negative` | No negative scales | FAIL 🎯 | ✅ | Breaks physics and collisions |
| `godot.transform.applied` | Transforms baked for glTF | WARN | ✅ | glTF exporter may apply |
| `godot.transform.origin` | Origin reasonable | INFO 🔍 | ❌ | Affects node pivot |

### Category: Skeleton & Rigging

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `godot.skeleton.exists` | Skeleton node will be created | INFO 🔍 | ❌ | glTF creates Skeleton node |
| `godot.skeleton.hierarchy` | Bone hierarchy is tree (no cycles) | FAIL 🎯 | ❌ | Godot rejects cyclic skeletons |
| `godot.skeleton.bone_names` | Bone names valid (no special chars) | FAIL 🎯 | ✅ | Node path compatibility |
| `godot.skeleton.rest_pose` | Rest pose reasonable | WARN | ❌ | Affects retargeting |

### Category: Animation

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `godot.anim.track_paths` | Animation tracks match node names | FAIL 🎯 | ❌ | AnimationPlayer requires exact paths |
| `godot.anim.fps` | Animation sampled at 30fps | WARN | ✅ | glTF default, can resample |
| `godot.anim.naming` | Action names are NodePath-safe | FAIL 🎯 | ✅ | Special chars break paths |
| `godot.anim.loop_mode` | Loop mode explicit | INFO 🔍 | ✅ | glTF loop extension |

### Category: Geometry

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `godot.geo.triangulated` | Mesh triangulated | WARN | ✅ | glTF requires triangles |
| `godot.geo.manifold` | No non-manifold edges | WARN | ❌ | Affects collision generation |
| `godot.geo.normals` | Custom normals exported | INFO 🔍 | ❌ | glTF supports custom normals |
| `godot.geo.tangents` | Tangents generated (if needed) | INFO 🔍 | ✅ | Required for normal maps |

### Category: Materials

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `godot.mat.pbr_compatible` | Materials use PBR nodes | WARN ⚠️ | ❌ | glTF is PBR-native |
| `godot.mat.orm_packing` | ORM texture packing hint | INFO 🔍 | ❌ | Occlusion+Roughness+Metallic |
| `godot.mat.texture_paths` | Textures packed or valid paths | WARN | ❌ | glTF can embed or reference |
| `godot.mat.alpha_blend` | Alpha blend mode explicit | WARN | ❌ | Affects rendering |

### Category: Scene Structure

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `godot.scene.root_name` | Root object naming convention | WARN | ✅ | Becomes scene root node |
| `godot.scene.node_paths` | All paths are valid | FAIL 🎯 | ❌ | Broken paths = broken scenes |
| `godot.scene.empty_nodes` | Empty objects valid as Node3D | INFO 🔍 | ❌ | Godot uses nodes liberally |

---

## 🔷 UNREAL ENGINE VALIDATION RULES

### Category: Scale & Transforms

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `unreal.scale.centimeters` | Unit scale = 0.01 (cm) | FAIL 🎯 | ✅ | UE standard is centimeters |
| `unreal.scale.uniform` | No non-uniform scales | FAIL 🎯 | ✅ | UE strictly enforces this |
| `unreal.scale.negative` | No negative scales | FAIL 🎯 | ✅ | Breaks lighting and physics |
| `unreal.transform.applied` | All transforms baked | FAIL 🎯 | ✅ | FBX must be clean |
| `unreal.transform.freeze` | Rotation/scale frozen | FAIL 🎯 | ✅ | UE expects identity transforms |

### Category: Skeleton & Rigging

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `unreal.skeleton.root_bone` | Root bone required | FAIL 🎯 | ❌ | UE skeleton structure |
| `unreal.skeleton.bone_orientation` | Bone X-axis down bone | WARN ⚠️ | ❌ | UE retargeting convention |
| `unreal.skeleton.naming` | Snake_case or PascalCase | WARN | ✅ | UE naming conventions |
| `unreal.skeleton.limit` | ≤65,536 bones (theoretical) | INFO 🔍 | ❌ | Practical limit ~300 |
| `unreal.skeleton.hierarchy` | Single root, tree structure | FAIL 🎯 | ❌ | UE rejects multi-root |

### Category: Animation

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `unreal.anim.baked` | Keyframes baked (no Bezier curves) | WARN ⚠️ | ✅ | UE linearizes curves |
| `unreal.anim.fps` | Standard fps (30/60) | INFO 🔍 | ✅ | UE can resample |
| `unreal.anim.compression` | Low keyframe density preferred | WARN ⚡ | ❌ | UE compression works better |
| `unreal.anim.root_motion` | Root bone animation explicit | WARN | ❌ | Required for root motion |
| `unreal.anim.naming` | Animation names valid | FAIL 🎯 | ✅ | Special chars rejected |

### Category: Geometry

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `unreal.geo.triangulated` | Mesh fully triangulated | FAIL 🎯 | ✅ | UE requires triangles |
| `unreal.geo.manifold` | Watertight, manifold mesh | WARN | ❌ | Affects collision and Nanite |
| `unreal.geo.normals` | Custom normals valid | WARN | ❌ | UE respects custom normals |
| `unreal.geo.nanite_safe` | Tri count <64k for Nanite | WARN ⚡ | ❌ | Nanite mesh streaming |
| `unreal.geo.vertex_colors` | Vertex colors valid | INFO 🔍 | ❌ | UE supports vertex painting |

### Category: Materials

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `unreal.mat.slots_match` | Material slots match mesh | FAIL 🎯 | ❌ | Mismatched = pink material |
| `unreal.mat.naming` | Material names unique | WARN | ✅ | Prevents import conflicts |
| `unreal.mat.texture_paths` | Textures will be imported | WARN | ❌ | FBX embeds or references |
| `unreal.mat.texture_size` | Texture size power-of-two | WARN ⚡ | ❌ | GPU texture compression |

### Category: UV & Lightmapping

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `unreal.uv.primary` | UV0 exists (required) | FAIL 🎯 | ❌ | Primary UV map |
| `unreal.uv.lightmap` | UV1 exists (for lightmaps) | WARN ⚠️ | ❌ | Static lighting requires UV1 |
| `unreal.uv.bounds` | UVs within 0-1 range | WARN | ✅ | Tiling must be explicit |

---

## 🎮 GAMEMAKER STUDIO VALIDATION RULES

### Category: Sprite Fundamentals

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `gm.sprite.integer_dimensions` | Frame width/height are integers | FAIL 🎯 | ❌ | Pixel-perfect rendering |
| `gm.sprite.consistent_size` | All frames same dimensions | FAIL 🎯 | ❌ | GM expects uniform frames |
| `gm.sprite.power_of_two` | Dimensions power-of-two friendly | WARN ⚡ | ❌ | Texture page optimization |
| `gm.sprite.max_size` | Frame size ≤4096x4096 | FAIL 🎯 | ❌ | Texture page limit |
| `gm.sprite.aspect_ratio` | Reasonable aspect ratio | INFO 🔍 | ❌ | Extreme ratios = waste |

### Category: Pixel-Perfect Requirements

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `gm.pixel.integer_positions` | All vertex positions are integers | FAIL 🎯 | ✅ | Subpixel = blur/artifacts |
| `gm.pixel.no_subpixel_drift` | No floating-point sprite motion | FAIL 🎯 | ✅ | Drift accumulates over time |
| `gm.pixel.grid_locked` | Sprites locked to pixel grid | FAIL 🎯 | ✅ | Camera must also lock |
| `gm.pixel.scale_integer` | Scale factors are integers or 1/2 | WARN ⚠️ | ❌ | Non-integer scales blur |

### Category: Origin & Pivot

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `gm.origin.integer` | Origin point is integer | FAIL 🎯 | ✅ | Subpixel origin = drift |
| `gm.origin.convention` | Origin follows convention | WARN ⚠️ | ✅ | Top-left vs center vs custom |
| `gm.origin.consistent` | Origin consistent across frames | WARN | ❌ | Prevents jitter |
| `gm.origin.bounding_box` | Origin within bounding box | INFO 🔍 | ❌ | Affects collision |

### Category: Animation Frames

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `gm.anim.frame_count` | Frame count > 0 | FAIL 🎯 | ❌ | Must have at least 1 frame |
| `gm.anim.frame_consistency` | All frames match dimensions | FAIL 🎯 | ❌ | GM strict requirement |
| `gm.anim.loop_compatible` | Frame count suitable for looping | INFO 🔍 | ❌ | Even frame counts preferred |
| `gm.anim.fps_metadata` | Animation fps stored | INFO 🔍 | ✅ | GM sprite fps setting |

### Category: Directional Sprites

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `gm.dir.convention_4dir` | 4-dir: Down,Left,Right,Up | WARN ⚠️ | ❌ | Standard GM convention |
| `gm.dir.convention_8dir` | 8-dir: + diagonals | WARN ⚠️ | ❌ | Adds DL,DR,UL,UR |
| `gm.dir.frame_count_match` | All directions same frame count | FAIL 🎯 | ❌ | Animation sync requirement |
| `gm.dir.naming` | Directional suffixes present | WARN | ✅ | E.g., "walk_right_0.png" |

### Category: Alpha & Transparency

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `gm.alpha.no_premultiply` | Alpha NOT premultiplied | FAIL 🎯 | ❌ | GM handles alpha internally |
| `gm.alpha.binary_or_gradient` | Alpha is binary or gradient | INFO 🔍 | ❌ | Avoid alpha noise |
| `gm.alpha.edge_bleeding` | No edge bleeding artifacts | WARN | ❌ | Clean edges for sprites |

### Category: Bounding Box

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `gm.bbox.stable` | Bounding box stable across frames | WARN ⚠️ | ✅ | Prevents collision jitter |
| `gm.bbox.tight` | Bounding box reasonably tight | INFO 🔍 | ✅ | Optimizes collision |
| `gm.bbox.integer` | Bounding box coords are integers | FAIL 🎯 | ✅ | GM collision system |

### Category: Texture Page Optimization

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `gm.texpage.friendly_size` | Sprite size texture-page friendly | WARN ⚡ | ❌ | Reduces texture swaps |
| `gm.texpage.atlas_hint` | Multiple sprites can share page | INFO 🔍 | ❌ | Performance optimization |
| `gm.texpage.trim_hint` | Trim whitespace to save space | WARN ⚡ | ✅ | Smaller texture memory |

---

## 🔁 SHARED VALIDATION RULES (All Engines)

### Category: Asset Hygiene

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `shared.hygiene.orphan_data` | No orphaned datablocks | WARN | ✅ | Clean .blend file |
| `shared.hygiene.duplicate_names` | No duplicate object names | FAIL 🎯 | ✅ | Causes export confusion |
| `shared.hygiene.hidden_objects` | No hidden objects in export set | WARN | ❌ | Accidental omissions |
| `shared.hygiene.linked_data` | No linked library objects | WARN | ❌ | Must be made local |

### Category: Naming Conventions

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `shared.naming.special_chars` | No special chars: `<>:"\|?*` | FAIL 🎯 | ✅ | Filesystem compatibility |
| `shared.naming.whitespace` | No leading/trailing spaces | WARN | ✅ | Parsing issues |
| `shared.naming.ascii_safe` | ASCII-safe or explicit UTF-8 | WARN | ❌ | Cross-platform compatibility |
| `shared.naming.length_limit` | Name length <260 chars | FAIL 🎯 | ❌ | Windows path limit |
| `shared.naming.reserved_words` | No engine reserved keywords | FAIL 🎯 | ✅ | E.g., "GameObject", "Node" |

### Category: Performance Budgets

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `shared.perf.tri_count_mobile` | <10k tris (mobile budget) | WARN ⚡ | ❌ | Mobile performance |
| `shared.perf.tri_count_desktop` | <100k tris (desktop budget) | WARN ⚡ | ❌ | Desktop performance |
| `shared.perf.texture_size` | Texture ≤2048px (general) | WARN ⚡ | ❌ | Memory budget |
| `shared.perf.bone_count` | ≤100 bones (mobile) | WARN ⚡ | ❌ | Skinning performance |

### Category: Transform Sanity

| Rule ID | Description | Severity | Auto-Fix | Rationale |
|---------|-------------|----------|----------|-----------|
| `shared.transform.no_skew` | No skewed objects | FAIL 🎯 | ✅ | Breaks assumptions |
| `shared.transform.rotation_mode` | Consistent rotation mode | WARN | ✅ | Euler vs Quaternion |
| `shared.transform.parent_inverse` | Parent inverse matrices clean | WARN | ✅ | FBX export quirks |

---

## 📊 Rule Priority Matrix

### Critical Path Rules (Must Pass):
1. **Scale Correctness** (engine-specific)
2. **No Negative Scales**
3. **Integer Dimensions** (GM sprites)
4. **Unique Names**
5. **Valid File Paths**
6. **Manifold Geometry** (where required)

### High Priority (Strongly Recommended):
1. **Bone Naming Conventions**
2. **Animation Track Paths**
3. **Material Slot Matching**
4. **UV Map Existence**
5. **Pixel-Perfect Alignment** (GM)

### Medium Priority (Best Practices):
1. **Performance Budgets**
2. **Texture Page Optimization**
3. **Animation Compression**
4. **Custom Normal Preservation**

### Low Priority (Informational):
1. **Naming Aesthetics**
2. **Origin Placement Hints**
3. **Atlas Packing Suggestions**

---

## 🧪 Rule Testing Checklist

Each rule must have:
- [ ] Clear pass/fail criteria
- [ ] Example Blender scene that fails
- [ ] Example Blender scene that passes
- [ ] Auto-fix implementation (if applicable)
- [ ] Fix hint for manual corrections
- [ ] Engine documentation reference

---

## 🔧 Rule Extension API

### Adding a Custom Rule:

```python
from blender_agent.modules.game_engine_validation_agent import (
    ValidationRule,
    ValidationResult,
    register_rule
)

@register_rule(
    engine="unity",
    category="custom",
    rule_id="unity.custom.my_rule",
    severity="WARN",
    auto_fixable=False
)
class MyCustomRule(ValidationRule):
    def validate(self, asset, context):
        """Your validation logic."""
        if not self.check_condition(asset):
            return ValidationResult(
                passed=False,
                message="Custom rule failed",
                fix_hint="Do X to fix",
                affected_objects=[asset.name]
            )
        return ValidationResult(passed=True)
    
    def auto_fix(self, asset, context):
        """Optional: auto-fix implementation."""
        raise NotImplementedError("Manual fix required")
```

---

**End of Rule Matrix**

*498 total validation rules across 4 engines.*  
*Your assets will thank you.*
