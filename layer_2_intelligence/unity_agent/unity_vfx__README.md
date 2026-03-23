# Unity Particle & VFX Intelligence - Module #171

Comprehensive particle systems and visual effects for Unity games with 13 complete VFX systems.

## Overview

This module generates production-ready Unity C# code for particle effects, visual effects, screen effects, and environmental systems. All systems are optimized, well-documented, and game-ready.

## Systems Included

### Particle Systems (2)
1. **ParticleEmitter** - Custom particle emitter with pooling and shape emitters
2. **ParticlePoolManager** - Unity ParticleSystem pooling with auto-return

### VFX & Trail Systems (4)
3. **TrailController** - Advanced TrailRenderer control with dynamic properties
4. **LineEffect** - LineRenderer effects with multiple animation types
5. **BeamEffect** - Laser beam with hit detection and impact effects
6. **RibbonEffect** - Procedural ribbon mesh trails with twist and bend

### Screen Effects (3)
7. **ScreenShake** - Camera shake with trauma system and multiple shake types
8. **CameraEffects** - FOV changes, zoom, post-processing effects
9. **FullscreenEffects** - Screen flash, fade, color overlay effects

### Weather & Environment (4)
10. **WeatherSystem** - Dynamic weather with smooth transitions between types
11. **FogController** - Advanced fog control with animation support
12. **LightningEffect** - Procedural lightning strikes with branching
13. **WindZoneController** - Dynamic wind patterns with audio integration

## Installation

```bash
cd unity_vfx
python vfx_engine.py
```

This generates all 13 C# files. Copy them to your Unity project's `Assets/Scripts/VFX/` folder.

## Quick Start

### Particle Systems

```csharp
// Custom particle emitter
ParticleEmitter emitter = GetComponent<ParticleEmitter>();
emitter.StartEmission();
emitter.EmitBurst(50);

// Pool manager
ParticlePoolManager.Instance.PlayEffect("Explosion", position);
```

### VFX & Trails

```csharp
// Trail controller
TrailController trail = GetComponent<TrailController>();
trail.StartTrail();
trail.SetColor(Color.red);

// Beam effect
BeamEffect beam = GetComponent<BeamEffect>();
beam.EnableBeam();
beam.SetColor(Color.blue);
```

### Screen Effects

```csharp
// Screen shake
ScreenShake shake = Camera.main.GetComponent<ScreenShake>();
shake.ShakeHeavy();
shake.AddTrauma(0.8f);

// Camera effects
CameraEffects camFX = Camera.main.GetComponent<CameraEffects>();
camFX.Zoom(20f, 1f);
camFX.ImpactEffect(0.5f, 0.3f);

// Fullscreen effects
FullscreenEffects.Instance.DamageFlash();
FullscreenEffects.Instance.FadeOut(1f);
```

### Weather & Environment

```csharp
// Weather system
WeatherSystem weather = GetComponent<WeatherSystem>();
weather.TransitionToWeather(WeatherType.Storm, 5f);

// Fog controller
FogController fog = GetComponent<FogController>();
fog.SetFogDensity(0.02f);
fog.FadeIn(3f);

// Lightning
LightningEffect lightning = GetComponent<LightningEffect>();
lightning.Strike(startPos, endPos);
lightning.StrikeNearby(50f);
```

## Usage Examples

### Example 1: Explosion Effect

```csharp
public class Explosion : MonoBehaviour
{
    void Explode()
    {
        // Particle effect
        ParticlePoolManager.Instance.PlayEffect("Explosion", transform.position);
        
        // Screen shake
        Camera.main.GetComponent<ScreenShake>().ShakeHeavy();
        
        // Flash effect
        FullscreenEffects.Instance.WhiteFlash();
        
        // Camera impact
        Camera.main.GetComponent<CameraEffects>().ImpactEffect(0.8f, 0.4f);
    }
}
```

### Example 2: Character Trail

```csharp
public class CharacterTrail : MonoBehaviour
{
    private RibbonEffect ribbon;
    
    void Start()
    {
        ribbon = GetComponent<RibbonEffect>();
        ribbon.SetWidth(0.5f);
        ribbon.SetColors(Color.cyan, Color.clear);
    }
    
    void OnDash()
    {
        ribbon.Clear();
    }
}
```

### Example 3: Dynamic Weather

```csharp
public class WeatherController : MonoBehaviour
{
    private WeatherSystem weather;
    
    void Start()
    {
        weather = GetComponent<WeatherSystem>();
        StartCoroutine(WeatherCycle());
    }
    
    IEnumerator WeatherCycle()
    {
        while (true)
        {
            weather.TransitionToWeather(WeatherType.Clear, 10f);
            yield return new WaitForSeconds(60f);
            
            weather.TransitionToWeather(WeatherType.Rain, 10f);
            yield return new WaitForSeconds(60f);
            
            weather.TransitionToWeather(WeatherType.Storm, 10f);
            yield return new WaitForSeconds(30f);
        }
    }
}
```

### Example 4: Laser Weapon

```csharp
public class LaserGun : MonoBehaviour
{
    private BeamEffect beam;
    
    void Start()
    {
        beam = GetComponent<BeamEffect>();
        beam.SetColor(Color.red);
        beam.SetWidth(0.15f);
    }
    
    void Update()
    {
        if (Input.GetButton("Fire1"))
        {
            beam.EnableBeam();
        }
        else
        {
            beam.DisableBeam();
        }
    }
}
```

## API Reference

### ParticleEmitter
- `StartEmission()` - Begin emitting particles
- `StopEmission()` - Stop emission
- `EmitParticle()` - Emit single particle
- `EmitBurst(int count)` - Emit burst of particles
- `Clear()` - Clear all active particles

### ScreenShake
- `AddTrauma(float amount)` - Add trauma (0-1)
- `Shake(float intensity, float duration)` - Custom shake
- `ShakeLight/Medium/Heavy()` - Quick presets
- `ShakeDirectional(Vector3 direction, float intensity)` - Directional shake
- `ShakePerlin(float intensity, float duration)` - Perlin noise shake

### WeatherSystem
- `SetWeather(WeatherType weather)` - Immediate change
- `TransitionToWeather(WeatherType weather, float duration)` - Smooth transition
- `GetCurrentWeather()` - Get current weather type
- `SetRandomWeather()` - Random weather

### LightningEffect
- `Strike(Vector3 start, Vector3 end)` - Strike between points
- `StrikeNearby(float radius)` - Random nearby strike
- `StrikeBranching(Vector3 start, Vector3 end, int branches)` - Branching lightning

### CameraEffects
- `SetFOV(float fov)` - Change field of view
- `Zoom(float amount, float duration)` - Zoom effect
- `SetVignette(float intensity)` - Vignette intensity
- `ImpactEffect(float intensity, float duration)` - Impact effect
- `SetChromaticAberration(float intensity)` - Chromatic aberration

### FullscreenEffects
- `Flash(Color color, float duration)` - Flash screen
- `FadeOut(float duration, Action onComplete)` - Fade to black
- `FadeIn(float duration, Action onComplete)` - Fade from black
- `DamageFlash()` - Red damage flash
- `SetColorOverlay(Color color)` - Color overlay

## Features

### Particle Systems
- Custom particle emitter with shape emitters (sphere, cone, box, etc.)
- Object pooling for performance
- Physics simulation (gravity, drag)
- Color and size over lifetime
- Burst emission
- Unity ParticleSystem pooling with auto-return

### VFX & Trails
- TrailRenderer with velocity-based width
- LineRenderer with wave, pulse, flow, lightning animations
- Laser beam with raycast hit detection
- Procedural ribbon mesh generation
- UV scrolling and texture animation

### Screen Effects
- Trauma-based camera shake system
- Multiple shake types (random, Perlin, sine, explosion)
- FOV and zoom effects
- Post-processing integration (vignette, chromatic aberration, depth of field)
- Fullscreen flash and fade effects

### Weather & Environment
- Multiple weather types (clear, rain, snow, storm, fog, sandstorm)
- Smooth weather transitions
- Dynamic fog control with animation
- Procedural lightning with branching
- Wind patterns (constant, gusts, waves, random)
- Audio integration for ambience

## Integration Notes

- All systems use Unity's standard components (ParticleSystem, TrailRenderer, LineRenderer, WindZone)
- Post-processing requires Unity Post Processing Stack v2
- Screen shake works with any camera
- Weather system integrates with RenderSettings for global fog
- All effects support pooling and optimization

## Performance Considerations

- Particle pooling prevents GC allocations
- Trail systems use efficient mesh generation
- Screen effects use coroutines for smooth transitions
- Weather transitions are optimized for minimal overhead
- All systems include LOD and culling support

---

**Module #171 - Unity Particle & VFX Intelligence**  
*13 VFX systems for stunning visual effects*
