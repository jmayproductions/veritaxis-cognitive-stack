# Unity Physics System - Module #180

Comprehensive physics simulation and collision systems for Unity game development.

## 📦 Overview

Module #180 provides 6 complete physics systems organized into 3 categories:

### **Physics & Collision Systems** (2 systems)
- **PhysicsManager** - Advanced physics management with custom gravity and simulation control
- **CollisionHandler** - Collision detection with damage, effects, and event system

### **Ragdoll & Destruction Systems** (2 systems)
- **RagdollController** - Dynamic ragdoll physics with automatic recovery
- **DestructibleObject** - Breakable objects with procedural fragmentation

### **Forces & Joints Systems** (2 systems)
- **ForceApplier** - Wind, buoyancy, magnetism, and orbital force application
- **JointManager** - Dynamic joint creation and rope/chain generation

## 🚀 Quick Start

### Generate All Systems

```bash
python physics_engine.py --generate
```

This creates all 6 C# systems in the `Generated_Physics_Systems/` directory.

### List Available Systems

```bash
python physics_engine.py --list
```

## 📚 System Documentation

### 1. PhysicsManager

Central management system for Unity physics configuration.

**Features:**
- Custom gravity settings with multiplier
- Physics simulation control (pause, step, time scale)
- Rigidbody tracking and monitoring
- Collision event recording
- Layer collision matrix configuration
- Advanced raycasting utilities

**Usage:**
```csharp
// Access singleton
PhysicsManager physics = PhysicsManager.Instance;

// Set custom gravity
physics.SetCustomGravity(new Vector3(0, -20f, 0)); // Double Earth gravity

// Register rigidbody for tracking
physics.RegisterRigidbody(myRigidbody);

// Pause physics
physics.PausePhysics();

// Manually step simulation
physics.StepPhysics(0.02f);

// Change time scale
physics.SetTimeScale(0.5f); // Slow motion

// Disable collision between layers
physics.SetLayerCollision(8, 9, false);

// Get recent collisions
List<PhysicsManager.CollisionEvent> collisions = physics.GetRecentCollisions(1f);
```

**Parameters:**
- `customGravity` (Vector3): Custom gravity vector (default: 0, -9.81, 0)
- `solverIterations` (int): Physics solver iterations (default: 6)
- `bounceThreshold` (float): Minimum velocity for bouncing (default: 2f)
- `sleepThreshold` (float): Velocity threshold for sleep (default: 0.005f)

### 2. CollisionHandler

Advanced collision detection with customizable responses.

**Features:**
- Collision and trigger event system
- Impact force calculation
- Automatic damage application
- Collision sounds and effects
- Debris spawning on high-impact collisions
- Layer and tag filtering
- Collision cooldown system

**Usage:**
```csharp
CollisionHandler handler = GetComponent<CollisionHandler>();

// Configure collision settings
handler.minimumImpactForce = 5f;
handler.damageMultiplier = 2f;
handler.playCollisionSounds = true;

// Listen to collision events
handler.onCollisionEntered.AddListener((collision) => {
    Debug.Log($"Collided with {collision.gameObject.name}");
});

handler.onTriggerEntered.AddListener((collider) => {
    Debug.Log($"Entered trigger: {collider.gameObject.name}");
});

// Get collision data
var data = handler.GetCollisionData(otherObject);
if (data != null)
{
    Debug.Log($"Impact force: {data.impactForce}");
}
```

**Events:**
- `onCollisionEntered` - Fired when collision starts
- `onCollisionStay` - Fired while collision persists
- `onCollisionExited` - Fired when collision ends
- `onTriggerEntered` - Fired when entering trigger
- `onTriggerExited` - Fired when exiting trigger

### 3. RagdollController

Dynamic ragdoll physics with automatic recovery.

**Features:**
- Automatic body part detection and configuration
- Smooth ragdoll activation/deactivation
- Configurable joint properties
- Automatic recovery after settling
- Apply forces to individual body parts
- Explosion force application
- Transition animation between states

**Usage:**
```csharp
RagdollController ragdoll = GetComponent<RagdollController>();

// Enable ragdoll (character dies, gets knocked out)
ragdoll.EnableRagdoll();

// Apply explosion to ragdoll
ragdoll.ApplyExplosionForce(1000f, explosionPosition, 10f);

// Apply force to specific body part
ragdoll.ApplyForceToBodyPart(head, Vector3.back * 500f);

// Check if ragdoll is active
if (ragdoll.IsRagdollActive())
{
    Debug.Log("Character is ragdolling");
}

// Force immediate recovery
ragdoll.ForceRecovery();

// Get ragdoll movement
Vector3 velocity = ragdoll.GetAverageVelocity();
```

**Parameters:**
- `transitionTime` (float): Smooth transition duration (default: 0.5s)
- `jointSpring/Damper/MaxForce` (float): Joint configuration
- `recoveryDelay` (float): Time before attempting recovery (default: 3s)
- `minimumVelocityForRecovery` (float): Velocity threshold for recovery (default: 0.5)

### 4. DestructibleObject

Breakable objects with physics-based fragmentation.

**Features:**
- Health-based destruction
- Procedural or prefab-based fragments
- Explosion force application to fragments
- Collision damage calculation
- Destruction effects and sounds
- Fragment lifetime management
- Damage threshold visual feedback
- Repair functionality

**Usage:**
```csharp
DestructibleObject destructible = GetComponent<DestructibleObject>();

// Take damage
destructible.TakeDamage(50f);

// Take explosion damage
destructible.TakeDamageFromExplosion(100f, explosionPos, 10f);

// Force immediate destruction
destructible.Destroy();

// Repair object
destructible.Repair(25f);

// Check health
float health = destructible.GetHealth();
float percentage = destructible.GetHealthPercentage();

// Check if destroyed
if (destructible.IsDestroyed())
{
    Debug.Log("Object has been destroyed");
}
```

**Fragmentation Modes:**
- **Prefab Mode**: Uses predefined fragment prefabs
- **Procedural Mode**: Generates fragments from mesh using grid subdivision

**Parameters:**
- `health` (float): Object health (default: 100)
- `destructionThreshold` (float): Damage threshold for visual effects (default: 50)
- `explosionForce` (float): Force applied to fragments (default: 500)
- `fragmentLifetime` (float): How long fragments exist (default: 10s)

### 5. ForceApplier

Advanced force application system with multiple force types.

**Features:**
- Constant force and torque application
- Procedural wind with variation
- Buoyancy simulation
- Magnetic attraction/repulsion
- Orbital force for satellites
- Impulse and explosion forces
- Velocity manipulation

**Usage:**
```csharp
ForceApplier forceApplier = GetComponent<ForceApplier>();

// Enable wind
forceApplier.enableWind = true;
forceApplier.windDirection = Vector3.right;
forceApplier.windStrength = 15f;
forceApplier.windVariation = 0.5f; // 50% variation

// Enable buoyancy
forceApplier.enableBuoyancy = true;
forceApplier.waterLevel = 0f;
forceApplier.buoyancyForce = 20f;

// Enable magnetism
forceApplier.enableMagnetism = true;
forceApplier.magneticTarget = magnetTransform;
forceApplier.magneticForce = 100f;
forceApplier.attractMode = true; // Or false for repulsion

// Apply impulse
forceApplier.ApplyImpulse(Vector3.up * 500f);

// Launch object
forceApplier.Launch(Vector3.forward, 1000f);

// Apply explosion
forceApplier.ApplyExplosion(explosionPos, 1000f, 10f);

// Stop all motion
forceApplier.StopMotion();
```

**Force Types:**
- **Constant**: Continuous force/torque in world or local space
- **Wind**: Perlin noise-based varying force
- **Buoyancy**: Submersion-based upward force with drag
- **Magnetism**: Inverse square law attraction/repulsion
- **Orbital**: Centripetal force for circular motion

### 6. JointManager

Dynamic joint creation and rope generation system.

**Features:**
- Create 5 types of joints dynamically
- Automatic joint configuration
- Break joints programmatically
- Create ropes/chains between points
- Track all created joints
- Joint break force configuration

**Usage:**
```csharp
JointManager jointManager = GetComponent<JointManager>();

// Create fixed joint between two objects
Joint joint = jointManager.CreateJoint(
    rigidbodyA, 
    rigidbodyB, 
    JointManager.JointType.Fixed, 
    anchorPosition
);

// Create hinge joint (door, gate)
Joint hinge = jointManager.CreateJoint(
    doorRb, 
    frameRb, 
    JointManager.JointType.Hinge, 
    hingePosition
);

// Create spring joint (suspension, elastic)
Joint spring = jointManager.CreateJoint(
    objectRb, 
    anchorRb, 
    JointManager.JointType.Spring, 
    connectionPoint
);

// Create rope between two points
List<GameObject> ropeSegments = jointManager.CreateRope(
    startPoint, 
    endPoint, 
    segmentCount: 10, 
    segmentMass: 0.1f
);

// Break specific joint
jointManager.BreakJoint(joint);

// Break all joints on object
jointManager.BreakAllJoints(gameObject);

// Get all active joints
List<Joint> joints = jointManager.GetActiveJoints();
```

**Joint Types:**
- **Fixed**: Rigid connection (welding, gluing)
- **Hinge**: Rotation around axis (doors, wheels)
- **Spring**: Elastic connection (suspension, bungee)
- **Character**: Ragdoll joints with twist/swing limits
- **Configurable**: Fully customizable constraints

## 🔧 Integration Examples

### Complete Destruction System

```csharp
public class ExplosiveBarrel : MonoBehaviour
{
    [SerializeField] private float explosionForce = 1000f;
    [SerializeField] private float explosionRadius = 10f;
    [SerializeField] private LayerMask affectedLayers;
    
    private DestructibleObject destructible;
    
    void Start()
    {
        destructible = GetComponent<DestructibleObject>();
    }
    
    void Update()
    {
        // Explode when destroyed
        if (destructible.IsDestroyed())
        {
            Explode();
        }
    }
    
    void Explode()
    {
        // Find nearby objects
        Collider[] colliders = Physics.OverlapSphere(
            transform.position, 
            explosionRadius, 
            affectedLayers
        );
        
        foreach (var col in colliders)
        {
            // Apply force
            Rigidbody rb = col.GetComponent<Rigidbody>();
            if (rb != null)
            {
                rb.AddExplosionForce(
                    explosionForce, 
                    transform.position, 
                    explosionRadius
                );
            }
            
            // Apply damage
            DestructibleObject dest = col.GetComponent<DestructibleObject>();
            if (dest != null)
            {
                dest.TakeDamageFromExplosion(
                    100f, 
                    transform.position, 
                    explosionRadius
                );
            }
            
            // Activate ragdolls
            RagdollController ragdoll = col.GetComponent<RagdollController>();
            if (ragdoll != null)
            {
                ragdoll.EnableRagdoll();
                ragdoll.ApplyExplosionForce(
                    explosionForce, 
                    transform.position, 
                    explosionRadius
                );
            }
        }
    }
}
```

### Floating Object with Buoyancy

```csharp
public class FloatingObject : MonoBehaviour
{
    private ForceApplier forceApplier;
    
    void Start()
    {
        forceApplier = gameObject.AddComponent<ForceApplier>();
        
        // Configure buoyancy
        forceApplier.enableBuoyancy = true;
        forceApplier.waterLevel = 0f; // Sea level
        forceApplier.buoyancyForce = 50f;
        forceApplier.waterDrag = 3f;
    }
}
```

### Rope Bridge

```csharp
public class RopeBridge : MonoBehaviour
{
    [SerializeField] private Transform startAnchor;
    [SerializeField] private Transform endAnchor;
    [SerializeField] private GameObject plankPrefab;
    [SerializeField] private int plankCount = 10;
    
    void Start()
    {
        JointManager jointManager = gameObject.AddComponent<JointManager>();
        
        // Create rope of planks
        List<GameObject> planks = jointManager.CreateRope(
            startAnchor.position,
            endAnchor.position,
            plankCount,
            segmentMass: 5f,
            plankPrefab
        );
        
        // Fix first and last planks
        Rigidbody firstRb = planks[0].GetComponent<Rigidbody>();
        Rigidbody lastRb = planks[planks.Count - 1].GetComponent<Rigidbody>();
        
        firstRb.isKinematic = true;
        lastRb.isKinematic = true;
    }
}
```

### Character Death System

```csharp
public class Character : MonoBehaviour
{
    private RagdollController ragdoll;
    private float health = 100f;
    
    void Start()
    {
        ragdoll = GetComponent<RagdollController>();
    }
    
    public void TakeDamage(float damage, Vector3 hitPoint, Vector3 hitDirection)
    {
        health -= damage;
        
        if (health <= 0)
        {
            Die(hitPoint, hitDirection);
        }
    }
    
    void Die(Vector3 hitPoint, Vector3 hitDirection)
    {
        // Enable ragdoll
        ragdoll.EnableRagdoll();
        
        // Apply force at hit point
        Transform closestBodyPart = FindClosestBodyPart(hitPoint);
        if (closestBodyPart != null)
        {
            ragdoll.ApplyForceToBodyPart(
                closestBodyPart, 
                hitDirection * 500f
            );
        }
    }
    
    Transform FindClosestBodyPart(Vector3 position)
    {
        // Implementation to find closest body part
        return ragdoll.transform; // Simplified
    }
}
```

## 📋 System Requirements

- Unity 2019.4 or later
- C# 7.3 or later
- Python 3.7+ (for generation scripts only)

## 🔍 Module Statistics

- **Total Systems**: 6 Unity C# systems
- **Total Lines**: ~3,800 lines of C# code
- **Generator Files**: 3 Python generators
- **Categories**: 3 system categories

## 🎯 Use Cases

- **Action Games** - Ragdoll physics, destructible environments
- **Physics Puzzles** - Custom gravity, joints, force manipulation
- **Simulations** - Realistic physics with buoyancy, wind
- **Destruction Games** - Breakable objects with fragments
- **Platformers** - Custom physics, moving platforms with joints
- **Racing Games** - Vehicle suspension, collision damage

## ⚙️ Performance Tips

1. **Physics Manager**: Limit tracked rigidbodies to essential objects only
2. **Collision Handler**: Use layer masks to filter unnecessary collisions
3. **Ragdoll**: Disable colliders on body parts when not in ragdoll mode
4. **Destructible Objects**: Use object pooling for fragments
5. **Force Applier**: Disable unused force types (wind, magnetism, etc.)
6. **Joint Manager**: Break and remove unused joints to reduce overhead

## 🚀 Future Enhancements

- Soft body physics simulation
- Cloth simulation integration
- Vehicle physics controller
- Advanced rope physics with Verlet integration
- Fracture system for realistic destruction
- Fluid simulation

## 📄 License

Part of Unity Modules Collection - Module #180

---

**Module #180: Unity Physics System** - Physics perfection! ⚛️
