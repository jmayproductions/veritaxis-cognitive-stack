"""
Unity Physics System - Physics & Collision Generator
Module #180

Generates physics management and collision handling systems.
"""


class PhysicsCollisionGenerator:
    """Generator for physics and collision systems"""
    
    def generate_physics_manager(self) -> str:
        """
        Generate Physics Manager
        
        Advanced physics management and configuration
        """
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

/// <summary>
/// Physics Manager - Advanced physics management system
/// Part of Module #180: Unity Physics System
/// </summary>
public class PhysicsManager : MonoBehaviour
{
    private static PhysicsManager instance;
    public static PhysicsManager Instance => instance;
    
    [Header("Gravity Settings")]
    [SerializeField] private Vector3 customGravity = new Vector3(0, -9.81f, 0);
    [SerializeField] private bool useCustomGravity = false;
    [SerializeField] private float gravityMultiplier = 1f;
    
    [Header("Physics Settings")]
    [SerializeField] private float timeScale = 1f;
    [SerializeField] private int solverIterations = 6;
    [SerializeField] private int solverVelocityIterations = 1;
    [SerializeField] private float bounceThreshold = 2f;
    [SerializeField] private float sleepThreshold = 0.005f;
    [SerializeField] private float defaultContactOffset = 0.01f;
    
    [Header("Collision Matrix")]
    [SerializeField] private bool enableCollisionMatrix = true;
    
    [Header("Performance")]
    [SerializeField] private int maxPhysicsUpdatesPerFrame = 3;
    [SerializeField] private float fixedDeltaTime = 0.02f;
    
    [Header("Debug")]
    [SerializeField] private bool showDebugInfo = false;
    [SerializeField] private bool visualizeCollisions = false;
    
    private Dictionary<Rigidbody, PhysicsObjectData> trackedObjects;
    private List<CollisionEvent> recentCollisions;
    private float physicsTimer;
    
    [System.Serializable]
    public class PhysicsObjectData
    {
        public Rigidbody rigidbody;
        public Vector3 lastVelocity;
        public Vector3 lastAngularVelocity;
        public float mass;
        public bool isKinematic;
        public bool useGravity;
    }
    
    [System.Serializable]
    public class CollisionEvent
    {
        public GameObject objectA;
        public GameObject objectB;
        public Vector3 contactPoint;
        public Vector3 contactNormal;
        public float impactForce;
        public float timestamp;
    }
    
    private void Awake()
    {
        if (instance == null)
        {
            instance = this;
            DontDestroyOnLoad(gameObject);
            Initialize();
        }
        else
        {
            Destroy(gameObject);
        }
    }
    
    private void Initialize()
    {
        trackedObjects = new Dictionary<Rigidbody, PhysicsObjectData>();
        recentCollisions = new List<CollisionEvent>();
        
        ApplyPhysicsSettings();
    }
    
    private void FixedUpdate()
    {
        physicsTimer += Time.fixedDeltaTime;
        
        if (useCustomGravity)
        {
            ApplyCustomGravity();
        }
        
        UpdateTrackedObjects();
        CleanupOldCollisions();
    }
    
    private void Update()
    {
        if (showDebugInfo)
        {
            DisplayDebugInfo();
        }
    }
    
    /// <summary>
    /// Apply physics settings to Unity physics engine
    /// </summary>
    public void ApplyPhysicsSettings()
    {
        if (useCustomGravity)
        {
            Physics.gravity = customGravity * gravityMultiplier;
        }
        
        Physics.defaultSolverIterations = solverIterations;
        Physics.defaultSolverVelocityIterations = solverVelocityIterations;
        Physics.bounceThreshold = bounceThreshold;
        Physics.sleepThreshold = sleepThreshold;
        Physics.defaultContactOffset = defaultContactOffset;
        Time.fixedDeltaTime = fixedDeltaTime;
    }
    
    /// <summary>
    /// Apply custom gravity to all tracked objects
    /// </summary>
    private void ApplyCustomGravity()
    {
        foreach (var data in trackedObjects.Values)
        {
            if (data.rigidbody != null && !data.rigidbody.isKinematic && data.useGravity)
            {
                Vector3 gravity = customGravity * gravityMultiplier * data.rigidbody.mass;
                data.rigidbody.AddForce(gravity, ForceMode.Force);
            }
        }
    }
    
    /// <summary>
    /// Register rigidbody for tracking
    /// </summary>
    public void RegisterRigidbody(Rigidbody rb)
    {
        if (rb == null || trackedObjects.ContainsKey(rb))
            return;
        
        PhysicsObjectData data = new PhysicsObjectData
        {
            rigidbody = rb,
            lastVelocity = rb.velocity,
            lastAngularVelocity = rb.angularVelocity,
            mass = rb.mass,
            isKinematic = rb.isKinematic,
            useGravity = rb.useGravity
        };
        
        trackedObjects.Add(rb, data);
    }
    
    /// <summary>
    /// Unregister rigidbody from tracking
    /// </summary>
    public void UnregisterRigidbody(Rigidbody rb)
    {
        if (rb != null && trackedObjects.ContainsKey(rb))
        {
            trackedObjects.Remove(rb);
        }
    }
    
    /// <summary>
    /// Update tracked object data
    /// </summary>
    private void UpdateTrackedObjects()
    {
        List<Rigidbody> toRemove = new List<Rigidbody>();
        
        foreach (var kvp in trackedObjects)
        {
            if (kvp.Key == null)
            {
                toRemove.Add(kvp.Key);
                continue;
            }
            
            PhysicsObjectData data = kvp.Value;
            data.lastVelocity = kvp.Key.velocity;
            data.lastAngularVelocity = kvp.Key.angularVelocity;
        }
        
        foreach (var rb in toRemove)
        {
            trackedObjects.Remove(rb);
        }
    }
    
    /// <summary>
    /// Record collision event
    /// </summary>
    public void RecordCollision(GameObject objA, GameObject objB, ContactPoint contact, float force)
    {
        CollisionEvent collision = new CollisionEvent
        {
            objectA = objA,
            objectB = objB,
            contactPoint = contact.point,
            contactNormal = contact.normal,
            impactForce = force,
            timestamp = physicsTimer
        };
        
        recentCollisions.Add(collision);
        
        if (visualizeCollisions)
        {
            Debug.DrawRay(contact.point, contact.normal, Color.red, 1f);
        }
    }
    
    /// <summary>
    /// Cleanup old collision events
    /// </summary>
    private void CleanupOldCollisions()
    {
        float expirationTime = 5f;
        recentCollisions.RemoveAll(c => physicsTimer - c.timestamp > expirationTime);
    }
    
    /// <summary>
    /// Get velocity of rigidbody from last frame
    /// </summary>
    public Vector3 GetLastVelocity(Rigidbody rb)
    {
        if (trackedObjects.TryGetValue(rb, out PhysicsObjectData data))
        {
            return data.lastVelocity;
        }
        return Vector3.zero;
    }
    
    /// <summary>
    /// Calculate impact force between two rigidbodies
    /// </summary>
    public float CalculateImpactForce(Rigidbody rb1, Rigidbody rb2, Vector3 relativeVelocity)
    {
        float combinedMass = rb1.mass + rb2.mass;
        return relativeVelocity.magnitude * combinedMass;
    }
    
    /// <summary>
    /// Set time scale for physics
    /// </summary>
    public void SetTimeScale(float scale)
    {
        timeScale = Mathf.Clamp(scale, 0f, 2f);
        Time.timeScale = timeScale;
    }
    
    /// <summary>
    /// Pause physics
    /// </summary>
    public void PausePhysics()
    {
        Physics.autoSimulation = false;
    }
    
    /// <summary>
    /// Resume physics
    /// </summary>
    public void ResumePhysics()
    {
        Physics.autoSimulation = true;
    }
    
    /// <summary>
    /// Manually step physics simulation
    /// </summary>
    public void StepPhysics(float deltaTime)
    {
        Physics.Simulate(deltaTime);
    }
    
    /// <summary>
    /// Enable/disable collision between layers
    /// </summary>
    public void SetLayerCollision(int layer1, int layer2, bool enabled)
    {
        Physics.IgnoreLayerCollision(layer1, layer2, !enabled);
    }
    
    /// <summary>
    /// Get all collisions in recent history
    /// </summary>
    public List<CollisionEvent> GetRecentCollisions(float timeWindow = 1f)
    {
        return recentCollisions
            .Where(c => physicsTimer - c.timestamp <= timeWindow)
            .ToList();
    }
    
    /// <summary>
    /// Display debug information
    /// </summary>
    private void DisplayDebugInfo()
    {
        int activeRigidbodies = trackedObjects.Count;
        int recentCollisionCount = GetRecentCollisions(1f).Count;
        
        Debug.Log($"[PhysicsManager] Active Rigidbodies: {activeRigidbodies}, Recent Collisions: {recentCollisionCount}");
    }
    
    /// <summary>
    /// Raycast with custom settings
    /// </summary>
    public bool Raycast(Vector3 origin, Vector3 direction, out RaycastHit hit, float maxDistance, LayerMask layerMask)
    {
        return Physics.Raycast(origin, direction, out hit, maxDistance, layerMask);
    }
    
    /// <summary>
    /// Sphere cast for rounded collision detection
    /// </summary>
    public bool SphereCast(Vector3 origin, float radius, Vector3 direction, out RaycastHit hit, float maxDistance)
    {
        return Physics.SphereCast(origin, radius, direction, out hit, maxDistance);
    }
    
    /// <summary>
    /// Box cast for box-shaped collision detection
    /// </summary>
    public bool BoxCast(Vector3 center, Vector3 halfExtents, Vector3 direction, out RaycastHit hit, Quaternion orientation, float maxDistance)
    {
        return Physics.BoxCast(center, halfExtents, direction, out hit, orientation, maxDistance);
    }
    
    /// <summary>
    /// Get gravity for specific object
    /// </summary>
    public Vector3 GetGravity()
    {
        return Physics.gravity;
    }
    
    /// <summary>
    /// Set custom gravity
    /// </summary>
    public void SetCustomGravity(Vector3 gravity)
    {
        customGravity = gravity;
        useCustomGravity = true;
        ApplyPhysicsSettings();
    }
}
'''
    
    def generate_collision_handler(self) -> str:
        """
        Generate Collision Handler
        
        Advanced collision detection and response
        """
        return '''using UnityEngine;
using System.Collections.Generic;
using UnityEngine.Events;

/// <summary>
/// Collision Handler - Advanced collision detection and response
/// Part of Module #180: Unity Physics System
/// </summary>
public class CollisionHandler : MonoBehaviour
{
    [Header("Collision Settings")]
    [SerializeField] private bool enableCollisionDetection = true;
    [SerializeField] private bool detectTriggers = true;
    [SerializeField] private float minimumImpactForce = 1f;
    
    [Header("Collision Response")]
    [SerializeField] private bool applyDamageOnCollision = false;
    [SerializeField] private float damageMultiplier = 1f;
    [SerializeField] private bool playCollisionSounds = true;
    [SerializeField] private AudioClip[] collisionSounds;
    
    [Header("Effects")]
    [SerializeField] private GameObject collisionEffectPrefab;
    [SerializeField] private float effectLifetime = 2f;
    [SerializeField] private bool spawnDebris = false;
    [SerializeField] private GameObject[] debrisPrefabs;
    
    [Header("Filtering")]
    [SerializeField] private LayerMask collisionLayers = -1;
    [SerializeField] private string[] ignoreTags;
    
    [Header("Events")]
    public UnityEvent<Collision> onCollisionEntered;
    public UnityEvent<Collision> onCollisionStay;
    public UnityEvent<Collision> onCollisionExited;
    public UnityEvent<Collider> onTriggerEntered;
    public UnityEvent<Collider> onTriggerExited;
    
    private Rigidbody rb;
    private AudioSource audioSource;
    private Dictionary<GameObject, float> lastCollisionTimes;
    private float collisionCooldown = 0.1f;
    
    [System.Serializable]
    public class CollisionData
    {
        public GameObject otherObject;
        public Vector3 contactPoint;
        public Vector3 contactNormal;
        public Vector3 relativeVelocity;
        public float impactForce;
        public float timestamp;
    }
    
    private void Awake()
    {
        rb = GetComponent<Rigidbody>();
        audioSource = GetComponent<AudioSource>();
        
        if (audioSource == null && playCollisionSounds)
        {
            audioSource = gameObject.AddComponent<AudioSource>();
            audioSource.playOnAwake = false;
        }
        
        lastCollisionTimes = new Dictionary<GameObject, float>();
        
        // Register with physics manager
        if (rb != null && PhysicsManager.Instance != null)
        {
            PhysicsManager.Instance.RegisterRigidbody(rb);
        }
    }
    
    private void OnDestroy()
    {
        // Unregister from physics manager
        if (rb != null && PhysicsManager.Instance != null)
        {
            PhysicsManager.Instance.UnregisterRigidbody(rb);
        }
    }
    
    private void OnCollisionEnter(Collision collision)
    {
        if (!enableCollisionDetection)
            return;
        
        if (!ShouldProcessCollision(collision.gameObject))
            return;
        
        ProcessCollision(collision);
        onCollisionEntered?.Invoke(collision);
    }
    
    private void OnCollisionStay(Collision collision)
    {
        if (!enableCollisionDetection)
            return;
        
        onCollisionStay?.Invoke(collision);
    }
    
    private void OnCollisionExit(Collision collision)
    {
        if (!enableCollisionDetection)
            return;
        
        onCollisionExited?.Invoke(collision);
    }
    
    private void OnTriggerEnter(Collider other)
    {
        if (!detectTriggers)
            return;
        
        if (!ShouldProcessCollision(other.gameObject))
            return;
        
        onTriggerEntered?.Invoke(other);
    }
    
    private void OnTriggerExit(Collider other)
    {
        if (!detectTriggers)
            return;
        
        onTriggerExited?.Invoke(other);
    }
    
    /// <summary>
    /// Check if collision should be processed
    /// </summary>
    private bool ShouldProcessCollision(GameObject other)
    {
        // Check layer mask
        if (((1 << other.layer) & collisionLayers) == 0)
            return false;
        
        // Check ignore tags
        foreach (string tag in ignoreTags)
        {
            if (other.CompareTag(tag))
                return false;
        }
        
        // Check cooldown
        if (lastCollisionTimes.TryGetValue(other, out float lastTime))
        {
            if (Time.time - lastTime < collisionCooldown)
                return false;
        }
        
        return true;
    }
    
    /// <summary>
    /// Process collision
    /// </summary>
    private void ProcessCollision(Collision collision)
    {
        // Calculate impact force
        Vector3 relativeVelocity = collision.relativeVelocity;
        float impactForce = 0f;
        
        if (rb != null)
        {
            Rigidbody otherRb = collision.rigidbody;
            if (otherRb != null && PhysicsManager.Instance != null)
            {
                impactForce = PhysicsManager.Instance.CalculateImpactForce(rb, otherRb, relativeVelocity);
            }
            else
            {
                impactForce = relativeVelocity.magnitude * rb.mass;
            }
        }
        
        // Check minimum force threshold
        if (impactForce < minimumImpactForce)
            return;
        
        // Record collision with physics manager
        if (PhysicsManager.Instance != null && collision.contactCount > 0)
        {
            PhysicsManager.Instance.RecordCollision(
                gameObject,
                collision.gameObject,
                collision.GetContact(0),
                impactForce
            );
        }
        
        // Update last collision time
        lastCollisionTimes[collision.gameObject] = Time.time;
        
        // Apply damage
        if (applyDamageOnCollision)
        {
            ApplyCollisionDamage(collision.gameObject, impactForce);
        }
        
        // Play sound
        if (playCollisionSounds && collisionSounds.Length > 0)
        {
            PlayCollisionSound(impactForce);
        }
        
        // Spawn effects
        if (collisionEffectPrefab != null && collision.contactCount > 0)
        {
            SpawnCollisionEffect(collision.GetContact(0).point, collision.GetContact(0).normal);
        }
        
        // Spawn debris
        if (spawnDebris && debrisPrefabs.Length > 0 && impactForce > minimumImpactForce * 2f)
        {
            SpawnDebris(collision.GetContact(0).point);
        }
    }
    
    /// <summary>
    /// Apply damage based on collision
    /// </summary>
    private void ApplyCollisionDamage(GameObject target, float impactForce)
    {
        float damage = impactForce * damageMultiplier;
        
        // Try to find health component on target
        var health = target.GetComponent<HealthComponent>();
        if (health != null)
        {
            health.TakeDamage(damage);
        }
        
        // Also apply to self if has health
        var selfHealth = GetComponent<HealthComponent>();
        if (selfHealth != null)
        {
            selfHealth.TakeDamage(damage * 0.5f); // Self takes less damage
        }
    }
    
    /// <summary>
    /// Play collision sound
    /// </summary>
    private void PlayCollisionSound(float impactForce)
    {
        if (audioSource == null || collisionSounds.Length == 0)
            return;
        
        AudioClip clip = collisionSounds[Random.Range(0, collisionSounds.Length)];
        float volume = Mathf.Clamp01(impactForce / 100f);
        audioSource.PlayOneShot(clip, volume);
    }
    
    /// <summary>
    /// Spawn collision effect
    /// </summary>
    private void SpawnCollisionEffect(Vector3 position, Vector3 normal)
    {
        GameObject effect = Instantiate(collisionEffectPrefab, position, Quaternion.LookRotation(normal));
        Destroy(effect, effectLifetime);
    }
    
    /// <summary>
    /// Spawn debris particles
    /// </summary>
    private void SpawnDebris(Vector3 position)
    {
        int debrisCount = Random.Range(2, 5);
        
        for (int i = 0; i < debrisCount; i++)
        {
            GameObject debrisPrefab = debrisPrefabs[Random.Range(0, debrisPrefabs.Length)];
            Vector3 randomOffset = Random.insideUnitSphere * 0.5f;
            GameObject debris = Instantiate(debrisPrefab, position + randomOffset, Random.rotation);
            
            Rigidbody debrisRb = debris.GetComponent<Rigidbody>();
            if (debrisRb != null)
            {
                debrisRb.AddExplosionForce(10f, position, 2f);
            }
            
            Destroy(debris, 5f);
        }
    }
    
    /// <summary>
    /// Get collision data for specific object
    /// </summary>
    public CollisionData GetCollisionData(GameObject other)
    {
        if (PhysicsManager.Instance != null)
        {
            var recentCollisions = PhysicsManager.Instance.GetRecentCollisions(0.1f);
            
            foreach (var collision in recentCollisions)
            {
                if (collision.objectA == gameObject && collision.objectB == other ||
                    collision.objectB == gameObject && collision.objectA == other)
                {
                    return new CollisionData
                    {
                        otherObject = other,
                        contactPoint = collision.contactPoint,
                        contactNormal = collision.contactNormal,
                        impactForce = collision.impactForce,
                        timestamp = collision.timestamp
                    };
                }
            }
        }
        
        return null;
    }
}

// Placeholder health component
public class HealthComponent : MonoBehaviour
{
    [SerializeField] private float maxHealth = 100f;
    private float currentHealth;
    
    private void Start()
    {
        currentHealth = maxHealth;
    }
    
    public void TakeDamage(float damage)
    {
        currentHealth -= damage;
        if (currentHealth <= 0)
        {
            Die();
        }
    }
    
    private void Die()
    {
        Destroy(gameObject);
    }
}
'''
    
    def generate_all_physics_collision_systems(self) -> dict:
        """Generate all physics and collision systems"""
        return {
            "PhysicsManager.cs": self.generate_physics_manager(),
            "CollisionHandler.cs": self.generate_collision_handler(),
        }
