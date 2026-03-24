# Unity Animation & IK Intelligence - Module #168

Complete animation and inverse kinematics system generator for Unity games. Generates production-ready C# code for character animation, IK, procedural motion, and rigging.

## 🌟 Features

### 🎬 Animation State Systems
- **Animation Controller**: Multi-layer animation control with parameters
- **Blend Tree Controller**: Smooth 1D/2D blend trees for movement
- **Animation Events**: Callback system for footsteps, attacks, etc.

### 🎯 Inverse Kinematics
- **Look-At IK**: Head and eye tracking with smooth transitions
- **Foot IK**: Automatic ground adaptation and slope handling
- **Hand IK**: Object interaction and two-handed grips

### 🌊 Procedural Animation
- **Procedural Motion**: Head bob, camera sway, recoil, breathing
- **Spring Systems**: Physics-based position and rotation springs
- **Curve Animator**: AnimationCurve-based procedural motion

### 🦴 Rigging Systems
- **Root Motion Controller**: Control animation-driven movement
- **Animation Matching**: Motion matching for smooth transitions
- **Ragdoll Controller**: Physics-based ragdoll with recovery

## 📦 What Gets Generated

The system generates **12 complete C# scripts** (~8,000+ lines):

| Category | Scripts | Lines |
|----------|---------|-------|
| Animation State | AnimationController, BlendTreeController, AnimationEvents | ~2,000 |
| IK Systems | LookAtIK, FootIK, HandIK | ~2,500 |
| Procedural | ProceduralMotion, SpringSystem, CurveAnimator | ~2,000 |
| Rigging | RootMotionController, AnimationMatching, RagdollController | ~1,500 |

## 🚀 Quick Start

### 1. Generate Animation Systems

```bash
python animation_engine.py
```

This generates all C# files in `Generated_Animation_Systems/` folder.

### 2. Copy to Unity

Copy all `.cs` files to your Unity project:
```
YourUnityProject/
└── Assets/
    └── Scripts/
        └── Animation/
            ├── AnimationController.cs
            ├── LookAtIK.cs
            ├── ProceduralMotion.cs
            └── ... (all generated files)
```

### 3. Basic Usage

```csharp
using UnityEngine;
using Game.Animation;

public class PlayerController : MonoBehaviour
{
    private AnimationController animController;
    private BlendTreeController blendTree;
    
    private void Start()
    {
        animController = GetComponent<AnimationController>();
        blendTree = GetComponent<BlendTreeController>();
    }
    
    private void Update()
    {
        // Get input
        Vector3 move = new Vector3(Input.GetAxis("Horizontal"), 0f, Input.GetAxis("Vertical"));
        float speed = move.magnitude;
        
        // Update animation
        blendTree.SetMovement(move, speed);
        
        // Jump
        if (Input.GetKeyDown(KeyCode.Space))
            animController.Trigger("Jump");
    }
}
```

## 📚 System Documentation

### Animation Controller

Multi-layer animation system with parameter control.

```csharp
var animController = GetComponent<AnimationController>();

// Play animation
animController.Play("Run", "Base", 0.2f); // name, layer, crossfade

// Set parameters
animController.SetFloat("Speed", 5f);
animController.SetBool("IsGrounded", true);
animController.SetInt("WeaponType", 1);
animController.Trigger("Attack");

// Layer control
animController.AddLayer("UpperBody", 0.8f);
animController.SetLayerWeight("UpperBody", 1f);

// State queries
bool isJumping = animController.IsInState("Jump");
```

### Blend Tree Controller

Smooth blend tree parameter control for movement.

```csharp
var blendTree = GetComponent<BlendTreeController>();

// Movement (2D blend)
blendTree.SetMovement(moveDirection, speed);

// Simple speed (1D blend)
blendTree.SetSpeed(5f);

// Directional (strafe)
blendTree.SetDirection(new Vector2(1f, 0f)); // right strafe
```

### Look-At IK

Head and eye tracking with auto-detection.

```csharp
var lookAtIK = gameObject.AddComponent<LookAtIK>();

// Manual target
lookAtIK.SetTarget(enemyTransform);

// Auto-find target
lookAtIK.autoFindTarget = true;
lookAtIK.detectionRange = 10f;
lookAtIK.detectionAngle = 60f;

// Weight control
lookAtIK.SetWeight(0.8f); // 0-1

// Clear target
lookAtIK.ClearTarget();
```

**Settings:**
- `lookAtWeight`: Overall look-at strength
- `bodyWeight`: Body rotation (0.3 default)
- `headWeight`: Head rotation (1.0 default)
- `eyesWeight`: Eye rotation (1.0 default)
- `clampWeight`: Rotation limits (0.5 default)

### Foot IK

Automatic ground adaptation.

```csharp
var footIK = gameObject.AddComponent<FootIK>();

footIK.ikWeight = 1f;
footIK.footOffset = 0.1f; // Height above ground
footIK.raycastDistance = 1.5f;
```

**Features:**
- Automatic raycasting for ground
- Matches ground normal (slopes)
- Smooth transitions
- Works with any terrain

### Hand IK

Object interaction and reaching.

```csharp
var handIK = gameObject.AddComponent<HandIK>();

// Grab with right hand
handIK.SetRightHandTarget(weaponGripTransform, 1f);

// Two-handed object
handIK.SetBothHandsTarget(rifleGripTransform, 1f);

// Release
handIK.ReleaseRightHand();
handIK.ReleaseBothHands();

// Custom weights
handIK.SetHandWeights(leftWeight, rightWeight);
```

**Use Cases:**
- Weapon grips
- Climbing ladders
- Opening doors
- Picking up objects

### Procedural Motion

Dynamic camera/weapon effects.

```csharp
var motion = gameObject.AddComponent<ProceduralMotion>();

// Head bob (walking/running)
motion.SetHeadBob(
    frequency: 1.5f,
    horizontalAmp: 0.1f,
    verticalAmp: 0.05f
);

// Camera sway (mouse movement)
motion.SetSway(
    amount: 0.02f,
    smooth: 6f,
    maxAngle: 5f
);

// Weapon recoil
motion.ApplyRecoil(0.1f);
```

**Effects:**
- Head bob: Walking/running motion
- Sway: Responsive to mouse movement
- Breathing: Idle breathing effect
- Recoil: Weapon kickback

### Spring System

Physics-based smooth motion.

```csharp
var spring = new Spring();
spring.stiffness = 100f;
spring.damping = 10f;
spring.mass = 1f;

// Update in loop
Vector3 newPosition = spring.Update(currentPosition, targetPosition, Time.deltaTime);

// Apply impulse (hit effect)
spring.AddImpulse(hitForce);
```

**Use Cases:**
- Camera following
- Weapon wobble
- Hit reactions
- Smooth UI transitions

### Curve Animator

Animate using curves.

```csharp
var curveAnim = gameObject.AddComponent<CurveAnimator>();

// Configure curves in inspector
curveAnim.animatePosition = true;
curveAnim.positionY.curve = myAnimationCurve;
curveAnim.positionY.duration = 2f;
curveAnim.positionY.loop = true;

// Control playback
curveAnim.Play();
curveAnim.Stop();
curveAnim.SetSpeed(2f);
```

### Root Motion Controller

Control animation-driven movement.

```csharp
var rootMotion = gameObject.AddComponent<RootMotionController>();

// Enable/disable
rootMotion.SetRootMotionEnabled(true);

// Control flags
rootMotion.SetRootMotionFlags(
    position: true,
    rotation: true
);

// Lock axes
rootMotion.lockY = true; // Keep vertical position

// Multipliers
rootMotion.SetPositionMultiplier(0.5f); // Half speed
rootMotion.SetRotationMultiplier(1.5f); // 1.5x rotation
```

### Animation Matching

Match animation to target position/rotation.

```csharp
var matching = gameObject.AddComponent<AnimationMatching>();

// Match during animation
matching.MatchTarget(
    AvatarTarget.RightHand,
    targetPosition,
    targetRotation,
    startTime: 0.2f,
    endTime: 0.8f
);
```

**Use Cases:**
- Climbing (match hands to ledge)
- Vaulting (match feet to vault point)
- Grabbing (match hand to object)

### Ragdoll Controller

Physics-based ragdoll.

```csharp
var ragdoll = GetComponent<RagdollController>();

// Enable ragdoll (death, knockdown)
ragdoll.EnableRagdoll();

// Apply force at point
ragdoll.ApplyForce(hitForce, hitPosition);

// Explosion
ragdoll.ApplyExplosion(explosionPos, 500f, 10f);

// Get up (recovery)
ragdoll.GetUp(); // Recovers after delay
```

## 🎮 Complete Examples

### Full Character Setup

```csharp
using UnityEngine;
using Game.Animation;

public class AdvancedCharacter : MonoBehaviour
{
    [Header("Animation")]
    private AnimationController animController;
    private BlendTreeController blendTree;
    private AnimationEvents animEvents;
    
    [Header("IK")]
    private LookAtIK lookAtIK;
    private FootIK footIK;
    private HandIK handIK;
    
    [Header("Root Motion")]
    private RootMotionController rootMotion;
    
    private void Start()
    {
        // Animation
        animController = GetComponent<AnimationController>();
        blendTree = GetComponent<BlendTreeController>();
        animEvents = GetComponent<AnimationEvents>();
        
        // IK
        lookAtIK = gameObject.AddComponent<LookAtIK>();
        footIK = gameObject.AddComponent<FootIK>();
        handIK = gameObject.AddComponent<HandIK>();
        
        // Root motion
        rootMotion = gameObject.AddComponent<RootMotionController>();
        rootMotion.SetRootMotionEnabled(true);
        
        // Events
        animEvents.OnFootstepLeft.AddListener(() => PlayFootstepSound());
        animEvents.OnAttackHit.AddListener(() => CheckHit());
    }
    
    private void Update()
    {
        HandleMovement();
        HandleActions();
    }
    
    private void HandleMovement()
    {
        Vector3 move = new Vector3(Input.GetAxis("Horizontal"), 0f, Input.GetAxis("Vertical"));
        float speed = move.magnitude * (Input.GetKey(KeyCode.LeftShift) ? 2f : 1f);
        
        blendTree.SetMovement(move, speed);
    }
    
    private void HandleActions()
    {
        if (Input.GetKeyDown(KeyCode.Space))
            animController.Trigger("Jump");
        
        if (Input.GetMouseButtonDown(0))
            animController.Trigger("Attack");
    }
    
    private void PlayFootstepSound()
    {
        // Play audio
    }
    
    private void CheckHit()
    {
        // Raycast for hit detection
    }
}
```

### First-Person Camera

```csharp
using UnityEngine;
using Game.Animation;

public class FPSCamera : MonoBehaviour
{
    private ProceduralMotion motion;
    private bool isWalking = false;
    
    private void Start()
    {
        motion = gameObject.AddComponent<ProceduralMotion>();
        
        // Walking settings
        motion.SetHeadBob(1.5f, 0.08f, 0.04f);
        motion.SetSway(0.015f, 8f, 4f);
        motion.enableBreathing = true;
    }
    
    public void OnFire()
    {
        // Weapon recoil
        motion.ApplyRecoil(0.08f);
    }
}
```

### Combat System

```csharp
using UnityEngine;
using Game.Animation;

public class CombatCharacter : MonoBehaviour
{
    private AnimationController animController;
    private LookAtIK lookAtIK;
    private RagdollController ragdoll;
    
    [SerializeField] private Transform enemy;
    
    private void Start()
    {
        animController = GetComponent<AnimationController>();
        lookAtIK = gameObject.AddComponent<LookAtIK>();
        ragdoll = GetComponent<RagdollController>();
        
        // Look at enemy
        lookAtIK.SetTarget(enemy);
    }
    
    public void TakeDamage(Vector3 hitPoint, Vector3 hitForce, float damage)
    {
        if (damage >= 100f)
        {
            // Death - enable ragdoll
            ragdoll.EnableRagdoll();
            ragdoll.ApplyForce(hitForce * 5f, hitPoint);
        }
        else
        {
            // Hit reaction
            animController.Trigger("Hit");
        }
    }
}
```

## 🔧 API Quick Reference

| System | Component | Key Method |
|--------|-----------|------------|
| Animation | `AnimationController` | `Play(state, layer, fade)` |
| Blend | `BlendTreeController` | `SetMovement(dir, speed)` |
| Look-At | `LookAtIK` | `SetTarget(transform)` |
| Foot | `FootIK` | `SetWeight(weight)` |
| Hand | `HandIK` | `SetRightHandTarget(target, weight)` |
| Motion | `ProceduralMotion` | `ApplyRecoil(amount)` |
| Spring | `Spring` | `Update(current, target, dt)` |
| Root | `RootMotionController` | `SetRootMotionEnabled(bool)` |
| Ragdoll | `RagdollController` | `EnableRagdoll()` |

## ⚡ Performance Tips

### Update Frequencies

```csharp
// IK: Every frame (built-in OnAnimatorIK)
// Blend trees: Every frame (lightweight)
// Look-at: Every frame with auto-find, or on-demand
// Foot IK: Every frame (uses raycasts, but cached)

// Optimize look-at auto-find:
lookAtIK.detectionRange = 8f; // Smaller range
InvokeRepeating("FindTarget", 0f, 0.5f); // Less frequent
```

### Ragdoll Optimization

```csharp
// Disable ragdoll rigidbodies when not active
ragdoll.DisableRagdoll(); // Makes rigidbodies kinematic

// Use simplified collision
// Use capsule colliders instead of mesh colliders

// Limit ragdoll distance
float distToCamera = Vector3.Distance(transform.position, Camera.main.transform.position);
if (distToCamera > 50f)
    ragdoll.DisableRagdoll();
```

## 📋 Requirements

- Unity 2020.3 or higher
- Humanoid rig for IK systems
- Animator component with controller

## 🗂️ Project Structure

```
unity_animation_ik/
├── animation_engine.py             # Main generator engine
├── generators/
│   ├── animation_state.py          # State machines, blend trees
│   ├── ik_systems.py               # Look-at, foot, hand IK
│   ├── procedural_animation.py     # Procedural motion, springs
│   └── rigging_systems.py          # Root motion, matching, ragdoll
├── README.md                       # This file
└── Generated_Animation_Systems/    # Output folder
    ├── AnimationController.cs
    ├── LookAtIK.cs
    ├── ProceduralMotion.cs
    └── ... (12 total files)
```

## 🚀 Next Steps

1. **Run generator**: `python animation_engine.py`
2. **Copy to Unity**: Place files in Assets/Scripts/Animation/
3. **Try examples**: Use provided example scripts
4. **Setup animator**: Create Animator Controller in Unity
5. **Add components**: Attach scripts to character

---

**Module #168 - Unity Animation & IK Intelligence**  
*Complete animation and IK system generation for Unity games*
